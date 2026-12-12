"""Decoder-only transformer from scratch with hookable internals.

Architecture per modern GPT-family conventions:
- RoPE positional encoding (Su et al., 2024)
- Pre-RMSNorm (instead of LayerNorm)
- ReLU activation (grokking standard)
- Multi-head attention (each head independent for interpretability)
- Hook points at every sublayer for TransformerLens compatibility
- Causal masking for autoregressive generation

Usage:
    model = DecoderOnlyTransformer(
        vocab_size=100, d_model=128, n_layers=4, n_heads=4, max_seq_len=256
    )
    logits = model(x)  # (batch, seq_len, vocab_size)
    logits, cache = model(x, return_cache=True)  # with activations
"""

from __future__ import annotations

from typing import Any, Optional

import torch
from torch import nn


class RMSNorm(nn.Module):
    """Root Mean Square Layer Normalization.

    Pre-RMSNorm is the modern standard (Gemma, Llama, etc.).
    Unlike LayerNorm, no mean-centering — only scales by RMS.
    """

    def __init__(self, d_model: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.scale = nn.Parameter(torch.ones(d_model))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        rms = x.norm(dim=-1, keepdim=True) / (x.size(-1) ** 0.5)
        out: torch.Tensor = x / (rms + self.eps) * self.scale
        return out


class RotaryEmbedding(nn.Module):
    """Rotary Positional Embedding (RoPE) — Su et al., 2024.

    Applies rotation to query and key vectors based on position,
    giving the model a natural notion of relative position.
    """

    inv_freq: torch.Tensor  # a registered buffer

    def __init__(self, d_head: int, max_seq_len: int = 4096, base: float = 10000.0) -> None:
        super().__init__()
        inv_freq = 1.0 / (base ** (torch.arange(0, d_head, 2).float() / d_head))
        self.register_buffer("inv_freq", inv_freq)
        self.max_seq_len = max_seq_len
        self.d_head = d_head

    def forward(self, x: torch.Tensor, position_ids: torch.Tensor) -> torch.Tensor:
        B, S = position_ids.shape
        # (B, S, d_head/2)
        freqs = position_ids.float().unsqueeze(-1) * self.inv_freq.unsqueeze(0)
        # `_rotate_half` splits the last dim into two *halves* (chunk), not
        # interleaved pairs — so cos/sin must be built by concatenating the
        # frequency block with itself, not by repeat_interleave. The two
        # conventions require different rotation-matrix layouts; mixing them
        # (as a previous version did) still gives every position an
        # injective signal, so training doesn't obviously break, but the
        # relative-position property RoPE exists for — that the attention
        # score between positions i and j depends only on i - j — does not
        # hold. See tests/test_decoder_only_transformer.py for the check.
        emb = torch.cat([freqs, freqs], dim=-1)  # (B, S, d_head)
        cos = emb.cos().view(B, 1, S, self.d_head)
        sin = emb.sin().view(B, 1, S, self.d_head)
        x_rotated = x * cos + self._rotate_half(x) * sin
        return x_rotated

    @staticmethod
    def _rotate_half(x: torch.Tensor) -> torch.Tensor:
        x1, x2 = x.chunk(2, dim=-1)
        return torch.cat((-x2, x1), dim=-1)


class Attention(nn.Module):
    """Multi-head causal self-attention with RoPE."""

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        max_seq_len: int,
        dropout: float = 0.0,
        rotary_base: float = 10000.0,
    ) -> None:
        super().__init__()
        assert d_model % n_heads == 0
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_model // n_heads
        self.max_seq_len = max_seq_len
        self.head_mask: Optional[torch.Tensor] = None

        self.W_Q = nn.Linear(d_model, d_model, bias=False)
        self.W_K = nn.Linear(d_model, d_model, bias=False)
        self.W_V = nn.Linear(d_model, d_model, bias=False)
        self.W_O = nn.Linear(d_model, d_model, bias=False)
        self.dropout = nn.Dropout(dropout)

        self.rope = RotaryEmbedding(self.d_head, max_seq_len, base=rotary_base)

        self.causal_mask: torch.Tensor
        self.register_buffer(
            "causal_mask",
            torch.triu(torch.full((1, 1, max_seq_len, max_seq_len), float("-inf")), diagonal=1),
            persistent=False,
        )

    def forward(
        self,
        x: torch.Tensor,
        position_ids: torch.Tensor,
        past_kv: Optional[tuple[torch.Tensor, torch.Tensor]] = None,
        cache: Optional[dict[str, Any]] = None,
        cache_prefix: str = "",
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, torch.Tensor]]:
        B, S, D = x.shape

        Q = self.W_Q(x).view(B, S, self.n_heads, self.d_head).transpose(1, 2)
        K_this_step = self.W_K(x).view(B, S, self.n_heads, self.d_head).transpose(1, 2)
        V_this_step = self.W_V(x).view(B, S, self.n_heads, self.d_head).transpose(1, 2)

        Q = self.rope(Q, position_ids)
        K_this_step = self.rope(K_this_step, position_ids)

        if past_kv is not None:
            past_K, past_V = past_kv
            K = torch.cat([past_K, K_this_step], dim=2)
            V = torch.cat([past_V, V_this_step], dim=2)
        else:
            K, V = K_this_step, V_this_step

        attn_scores = Q @ K.transpose(-2, -1) / (self.d_head**0.5)
        # The causal mask must be sliced at the query's absolute position, not
        # at row 0. With a KV cache the query is a single token at absolute
        # position `offset`, so slicing `[:, :, :S, :]` would take row 0 and let
        # the decoded token attend only to position 0 — silently collapsing
        # generation to a function of the first token. `position_ids` starts at
        # the cached length (see DecoderOnlyTransformer.forward), so its first
        # entry *is* the offset.
        offset = int(position_ids[0, 0].item()) if position_ids.numel() else 0
        attn_scores = attn_scores + self.causal_mask[:, :, offset : offset + S, : K.size(2)]
        attn_probs = attn_scores.softmax(dim=-1)
        attn_probs = self.dropout(attn_probs)

        attn_out = attn_probs @ V
        attn_out = attn_out.transpose(1, 2).contiguous().view(B, S, D)

        if self.head_mask is not None:
            mask = self.head_mask.repeat_interleave(self.d_head).view(1, 1, D).to(x.device, x.dtype)
            attn_out = attn_out * mask

        attn_out = self.W_O(attn_out)

        if cache is not None:
            cache[f"{cache_prefix}.Q"] = Q.detach().cpu()
            # `.K`/`.V` are the FULL sequence (past + this step), which is what
            # circuit analysis wants. They are therefore useless for growing a
            # KV cache: concatenating past + cache[".K"] would double the cache
            # every step, which is exactly what the old generate() did. The
            # pre-concatenation tensors for this step alone live in `.K_new` /
            # `.V_new`; those are what `_extend_past_kv` consumes.
            cache[f"{cache_prefix}.K"] = K.detach().cpu()
            cache[f"{cache_prefix}.V"] = V.detach().cpu()
            cache[f"{cache_prefix}.K_new"] = K_this_step.detach().cpu()
            cache[f"{cache_prefix}.V_new"] = V_this_step.detach().cpu()
            cache[f"{cache_prefix}.attn_probs"] = attn_probs.detach().cpu()
            cache[f"{cache_prefix}.attn_out"] = attn_out.detach().cpu()

        return attn_out, (K, V)


class MLP(nn.Module):
    """Two-layer MLP with ReLU activation (grokking standard)."""

    def __init__(self, d_model: int, d_mlp: int, dropout: float = 0.0) -> None:
        super().__init__()
        self.W_in = nn.Linear(d_model, d_mlp, bias=False)
        self.W_out = nn.Linear(d_mlp, d_model, bias=False)
        self.dropout = nn.Dropout(dropout)

    def forward(
        self, x: torch.Tensor, cache: Optional[dict[str, Any]] = None, cache_prefix: str = ""
    ) -> torch.Tensor:
        hidden = torch.relu(self.W_in(x))
        hidden = self.dropout(hidden)
        out = self.W_out(hidden)

        if cache is not None:
            cache[f"{cache_prefix}.mlp_pre"] = hidden.detach().cpu()
            cache[f"{cache_prefix}.mlp_out"] = out.detach().cpu()

        result: torch.Tensor = out
        return result


class TransformerBlock(nn.Module):
    """Single transformer block: Attention + MLP with Pre-RMSNorm and residual connections."""

    def __init__(
        self, d_model: int, n_heads: int, d_mlp: int, max_seq_len: int, dropout: float = 0.0,
        rotary_base: float = 10000.0, rmsnorm_eps: float = 1e-6
    ) -> None:
        super().__init__()
        self.ln_attn = RMSNorm(d_model, eps=rmsnorm_eps)
        self.attn = Attention(d_model, n_heads, max_seq_len, dropout, rotary_base)
        self.ln_mlp = RMSNorm(d_model, eps=rmsnorm_eps)
        self.mlp = MLP(d_model, d_mlp, dropout)

    def forward(
        self,
        x: torch.Tensor,
        position_ids: torch.Tensor,
        past_kv: Optional[tuple[torch.Tensor, torch.Tensor]] = None,
        cache: Optional[dict[str, Any]] = None,
        layer_idx: int = 0,
    ) -> tuple[torch.Tensor, Optional[tuple[torch.Tensor, torch.Tensor]]]:
        prefix = f"blocks.{layer_idx}"

        if cache is not None:
            cache[f"{prefix}.resid_pre"] = x.detach().cpu()

        h = self.ln_attn(x)
        if cache is not None:
            cache[f"{prefix}.ln_attn"] = h.detach().cpu()

        attn_out, kv = self.attn(h, position_ids, past_kv, cache, f"{prefix}.attn")
        x = x + attn_out

        if cache is not None:
            cache[f"{prefix}.resid_mid"] = x.detach().cpu()

        h = self.ln_mlp(x)
        if cache is not None:
            cache[f"{prefix}.ln_mlp"] = h.detach().cpu()

        mlp_out = self.mlp(h, cache, f"{prefix}")
        x = x + mlp_out

        if cache is not None:
            cache[f"{prefix}.resid_post"] = x.detach().cpu()

        return x, kv


class DecoderOnlyTransformer(nn.Module):
    """Full decoder-only transformer with hookable internals.

    Architecture:
        Embed → RoPE → [Block × N] → RMSNorm → Unembed

    Args:
        vocab_size: Size of vocabulary.
        d_model: Residual stream dimension.
        n_layers: Number of transformer blocks.
        n_heads: Number of attention heads per block.
        d_mlp: MLP hidden dimension (typically 4× d_model).
        max_seq_len: Maximum sequence length.
        dropout: Dropout probability.
        tie_weights: Tie embedding and unembedding weights.
    """

    def __init__(
        self,
        vocab_size: int,
        d_model: int = 128,
        n_layers: int = 4,
        n_heads: int = 4,
        d_mlp: Optional[int] = None,
        max_seq_len: int = 256,
        dropout: float = 0.0,
        tie_weights: bool = False,
        rotary_base: float = 10000.0,
        rmsnorm_eps: float = 1e-6,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_layers = n_layers
        self.n_heads = n_heads
        self.max_seq_len = max_seq_len

        if d_mlp is None:
            d_mlp = 4 * d_model
        self.d_mlp = d_mlp

        self.embed = nn.Embedding(vocab_size, d_model)
        self.blocks = nn.ModuleList(
            [
                TransformerBlock(
                    d_model, n_heads, d_mlp, max_seq_len, dropout, rotary_base, rmsnorm_eps
                )
                for _ in range(n_layers)
            ]
        )
        self.ln_final = RMSNorm(d_model, eps=rmsnorm_eps)
        self.unembed = nn.Linear(d_model, vocab_size, bias=False)

        if tie_weights:
            self.unembed.weight = self.embed.weight

        self._init_weights()

    def _init_weights(self) -> None:
        for p in self.parameters():
            if p.ndim >= 2:
                nn.init.normal_(p, mean=0.0, std=0.02)

    def forward(
        self,
        x: torch.Tensor,
        return_cache: bool = False,
        past_kv: Optional[list[Optional[tuple[torch.Tensor, torch.Tensor]]]] = None,
    ) -> tuple[torch.Tensor, Optional[dict[str, Any]]]:
        B, S = x.shape
        device = x.device

        # RoPE position offset. During incremental (KV-cached) decoding `x`
        # holds only the newest token, so S == 1 and a bare `arange(S)` would
        # rotary-encode every decoded token at position 0 — destroying the
        # relative-position property that RoPE exists for, and making the
        # cached path silently disagree with the full forward pass. Continue
        # from the length already in the cache instead.
        past_len = 0
        if past_kv is not None:
            for layer_kv in past_kv:
                if layer_kv is not None:
                    past_len = layer_kv[0].size(2)
                    break

        position_ids = (
            torch.arange(past_len, past_len + S, device=device).unsqueeze(0).expand(B, -1)
        )

        h = self.embed(x)

        cache: Optional[dict[str, Any]] = {} if return_cache else None

        if cache is not None:
            cache["hook_embed"] = h.detach().cpu()

        new_past_kv: list[Optional[tuple[torch.Tensor, torch.Tensor]]] = []

        for i, block in enumerate(self.blocks):
            past_kv_i = past_kv[i] if past_kv is not None and i < len(past_kv) else None
            h, kv = block(h, position_ids, past_kv_i, cache, i)
            new_past_kv.append(kv)

        h = self.ln_final(h)

        if cache is not None:
            cache["hook_ln_final"] = h.detach().cpu()

        logits = self.unembed(h)

        if cache is not None:
            cache["hook_logits"] = logits.detach().cpu()

        return logits, cache

    @staticmethod
    def _extend_past_kv(
        past_kv: list[Optional[tuple[torch.Tensor, torch.Tensor]]],
        cache: Optional[dict[str, Any]],
        device: torch.device,
    ) -> list[Optional[tuple[torch.Tensor, torch.Tensor]]]:
        """Merge the newest token's K/V out of the hook cache into `past_kv`.

        `forward(return_cache=True)` puts this step's K and V in
        `blocks.{i}.attn.K_new` / `.V_new` — the *pre-concatenation* tensors for
        this step alone. `blocks.{i}.attn.K` / `.V` hold the full sequence
        (past + this step) for circuit analysis, and must not be used here:
        concatenating them onto `past_kv` double-counts the cached prefix.

        The cache is on CPU (it is a diagnostic artifact), so it is moved back
        onto `device` before being concatenated.
        """
        if cache is None:
            return past_kv
        new_past: list[Optional[tuple[torch.Tensor, torch.Tensor]]] = []
        for i, existing in enumerate(past_kv):
            prefix = f"blocks.{i}.attn"
            if f"{prefix}.K_new" not in cache:
                new_past.append(existing)
                continue
            new_k = cache[f"{prefix}.K_new"].to(device)
            new_v = cache[f"{prefix}.V_new"].to(device)
            if existing is not None:
                new_past.append(
                    (
                        torch.cat([existing[0], new_k], dim=2),
                        torch.cat([existing[1], new_v], dim=2),
                    )
                )
            else:
                new_past.append((new_k, new_v))
        return new_past

    @torch.no_grad()
    def generate(
        self,
        input_ids: torch.Tensor,
        max_new_tokens: int = 50,
        temperature: float = 1.0,
        top_k: Optional[int] = None,
    ) -> torch.Tensor:
        """Autoregressive generation with a KV cache.

        The prompt is prefilled in one forward pass, then each new token is
        decoded with a single-token forward against the cache. This matches a
        full forward pass over the growing sequence, token for token — see
        `TestDecoderOnlyTransformer.test_kv_cache_semantics` and
        `test_generate_sees_the_whole_prompt`, which both failed against the
        previous implementation.
        """
        self.eval()
        generated = input_ids.clone()
        out: list[torch.Tensor] = []
        # Allocated up front so the single-token-prompt path (which never
        # prefills) has a well-defined cache to attend against.
        past_kv: list[Optional[tuple[torch.Tensor, torch.Tensor]]] = [None] * self.n_layers

        def sample_from(logits: torch.Tensor) -> torch.Tensor:
            next_token_logits = logits[:, -1, :] / temperature
            if top_k is not None:
                top_k_values, _ = torch.topk(next_token_logits, top_k, dim=-1)
                next_token_logits[next_token_logits < top_k_values[:, -1:]] = float("-inf")
            probs = torch.softmax(next_token_logits, dim=-1)
            return torch.multinomial(probs, num_samples=1)

        for _ in range(max_new_tokens):
            # Keep the context window bounded. Truncating invalidates the
            # cache, so drop it and re-prefill from the truncated prefix.
            if generated.size(1) > self.max_seq_len:
                generated = generated[:, -self.max_seq_len :]
                past_kv = [None] * self.n_layers
                logits, cache = self(generated, return_cache=True)
                past_kv = self._extend_past_kv(past_kv, cache, generated.device)
            else:
                # Prefill on the first step; a pure single-token step afterwards.
                if not out and generated.size(1) > 1:
                    past_kv = [None] * self.n_layers
                    logits, cache = self(generated, return_cache=True)
                    past_kv = self._extend_past_kv(past_kv, cache, generated.device)
                else:
                    logits, cache = self(
                        generated[:, -1:], past_kv=past_kv, return_cache=True
                    )
                    past_kv = self._extend_past_kv(past_kv, cache, generated.device)

            next_token = sample_from(logits)
            out.append(next_token)
            generated = torch.cat([generated, next_token], dim=-1)

        return generated

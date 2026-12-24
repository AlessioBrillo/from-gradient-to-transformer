"""Smoke tests for the induction heads experiment (Rung 1)."""

import argparse
import logging
from pathlib import Path

import pytest
import torch
from torch.utils.data import DataLoader

from src.experiments.exp1_induction_heads import (
    AttentionOnlyBlock,
    apply_config_presets,
    build_parser,
    causal_ablation,
    checkpoint_path_for_seed,
    diagnose_induction_formation,
    k_composition_scores,
    make_repeated_token_data,
    prefix_duplicate_probability,
    train_model,
)
from src.models.attention_only_transformer import AttentionOnlyTransformer


class TestAttentionOnlyTransformer:
    """Test the attention-only transformer."""

    def test_shape(self) -> None:
        """Output logits should have correct shape for next-token prediction."""
        model = AttentionOnlyTransformer(
            vocab_size=32, d_model=64, n_layers=2, n_heads=4, max_seq_len=64
        )
        x = torch.randint(0, 32, (4, 32))
        logits, attn = model(x, record_attn=True)
        assert logits.shape == (4, 32, 32), f"Expected (4, 32, 32), got {logits.shape}"
        assert attn is not None and len(attn) == 2  # 2 layers

    def test_causal_mask(self) -> None:
        """Attention should be causally masked (upper triangle = 0)."""
        block = AttentionOnlyBlock(d_model=32, n_heads=2)
        x = torch.randn(1, 10, 32)
        attn_records = []
        _ = block(x, past_attn=attn_records)
        attn_probs = attn_records[0]  # (1, 2, 10, 10)
        # Check that upper triangle (excluding diagonal) is ~0
        upper = torch.triu(torch.ones(10, 10), diagonal=1)
        causal_mass = (attn_probs[0, 0] * upper).sum()
        assert causal_mass < 0.01, f"Causal mask failed: {causal_mass:.4f} mass above diagonal"


class TestCausalAblation:
    """Falsification tests for the head_mask ablation mechanism.

    The old causal_ablation() hooked W_O's *output* and zeroed a slice of
    it — a d_model vector that had already mixed every head, so it zeroed an
    arbitrary residual-stream subspace, not a specific head's contribution.
    These tests would have failed against that implementation.
    """

    def test_ablating_all_heads_collapses_to_no_attention_baseline(self) -> None:
        """Zeroing every head in every block must reproduce the exact
        no-attention baseline: since head_mask zeroes each head's
        contribution *before* W_O mixes heads (bias=False), the block's
        output collapses to `residual + W_O(0) == residual`, i.e. attention
        never touches the residual stream at all.
        """
        torch.manual_seed(0)
        model = AttentionOnlyTransformer(
            vocab_size=16, d_model=32, n_layers=2, n_heads=4, max_seq_len=16
        )
        model.eval()
        x = torch.randint(0, 16, (2, 10))

        for block in model.blocks:
            block.head_mask = torch.zeros(block.n_heads)
        with torch.no_grad():
            ablated_logits, _ = model(x, record_attn=False)
        for block in model.blocks:
            block.head_mask = None

        with torch.no_grad():
            positions = torch.arange(x.shape[1]).unsqueeze(0)
            h = model.embed(x) + model.pos_embed(positions)
            h = model.ln_final(h)
            baseline_logits = model.unembed(h)

        assert torch.allclose(ablated_logits, baseline_logits, atol=1e-5), (
            "All-heads ablation should exactly match the no-attention baseline"
        )

    def test_head_mask_is_restored_after_ablation(self) -> None:
        """causal_ablation() must clear head_mask when it finishes, so a
        later unrelated forward pass isn't silently still ablated."""
        torch.manual_seed(0)
        model = AttentionOnlyTransformer(
            vocab_size=16, d_model=32, n_layers=1, n_heads=2, max_seq_len=16
        )
        train, _ = make_repeated_token_data(
            vocab_size=16, seq_len=10, num_train=8, num_val=8, seed=0
        )
        loader = torch.utils.data.DataLoader(train, batch_size=4)

        causal_ablation(model, loader, layer=0, head=0)

        assert model.blocks[0].head_mask is None

    def test_ablating_one_head_only_zeroes_that_head(self) -> None:
        """Ablating head h should leave the other heads' contribution to the
        pre-W_O output untouched (they aren't zeroed by the mask)."""
        block = AttentionOnlyBlock(d_model=32, n_heads=4)
        block.eval()
        x = torch.randn(1, 6, 32)

        with torch.no_grad():
            # Recompute the pre-W_O per-head output manually, once with no
            # mask and once with head 1 ablated, and compare head-by-head.
            def pre_wo_heads(mask: torch.Tensor | None) -> torch.Tensor:
                block.head_mask = mask
                h = block.ln(x)
                B, S, D = h.shape
                Q = block.W_Q(h).view(B, S, block.n_heads, block.d_head).transpose(1, 2)
                K = block.W_K(h).view(B, S, block.n_heads, block.d_head).transpose(1, 2)
                V = block.W_V(h).view(B, S, block.n_heads, block.d_head).transpose(1, 2)
                scores = Q @ K.transpose(-2, -1) / (block.d_head**0.5)
                causal = torch.triu(torch.full((S, S), float("-inf")), diagonal=1)
                probs = (scores + causal).softmax(dim=-1)
                out = probs @ V
                if mask is not None:
                    out = out * mask.view(1, block.n_heads, 1, 1)
                return out  # (B, n_heads, S, d_head)

            full = pre_wo_heads(None)
            mask = torch.ones(4)
            mask[1] = 0.0
            ablated = pre_wo_heads(mask)
            block.head_mask = None

        assert torch.allclose(ablated[:, 1], torch.zeros_like(ablated[:, 1]))
        for h_idx in (0, 2, 3):
            assert torch.allclose(ablated[:, h_idx], full[:, h_idx]), (
                f"Head {h_idx} should be unaffected by ablating head 1"
            )


class TestInductionData:
    """Test the repeated-token dataset."""

    def test_shapes(self) -> None:
        """Train dataset should produce correct shapes."""
        train, val = make_repeated_token_data(
            vocab_size=32, seq_len=64, num_train=100, num_val=20, seed=42
        )
        x, y = train[0]
        assert x.shape == (63,), f"Expected (63,), got {x.shape}"
        assert y.shape == (63,)

    def test_repeated_prefix(self) -> None:
        """Sequences should have the prefix repeated in the full tokens."""
        train, _ = make_repeated_token_data(
            vocab_size=8, seq_len=16, num_train=10, num_val=2, prefix_ratio=0.5, seed=42
        )
        # The underlying generation produces sequences where the first
        # half is repeated. The input is tokens[:-1] (next-token shift).
        # Check that the prefix pattern exists: positions [0,8) ≈ [8, 15)
        # in the input tensor (original tokens[:-1])
        x, y = train[0]
        prefix_len = int(16 * 0.5)
        # x[8] should equal x[0] (the repeated prefix start)
        assert x[0] == x[prefix_len], "First token should repeat at prefix boundary"

    def test_deterministic_seed(self) -> None:
        """Same seed should produce same data."""
        t1, _ = make_repeated_token_data(
            vocab_size=32, seq_len=64, num_train=100, num_val=20, seed=42
        )
        t2, _ = make_repeated_token_data(
            vocab_size=32, seq_len=64, num_train=100, num_val=20, seed=42
        )
        assert torch.equal(t1.tensors[0], t2.tensors[0]), "Deterministic seed check failed"


class TestPrefixDuplicateProbability:
    """Tests for the birthday-problem collision estimate (Micro-Phase 8, the
    Evidence Pass) — see prefix_duplicate_probability() and
    vault/06_production_ai/exercises/ex-03-induction-task-design.md."""

    def test_zero_for_trivially_short_prefix(self) -> None:
        assert prefix_duplicate_probability(vocab_size=100, prefix_len=1) == 0.0

    def test_matches_classic_birthday_problem(self) -> None:
        # The textbook case: 23 people, 365 days -> ~50.7% collision chance.
        p = prefix_duplicate_probability(vocab_size=365, prefix_len=23)
        assert abs(p - 0.507) < 0.01

    def test_increases_with_prefix_length(self) -> None:
        short = prefix_duplicate_probability(vocab_size=100, prefix_len=5)
        long = prefix_duplicate_probability(vocab_size=100, prefix_len=50)
        assert long > short

    def test_pre_2026_08_02_defaults_were_ill_posed(self) -> None:
        """Documents the bug this exercise found: vocab_size=32,
        prefix_len=32 (the old --vocab-size default at prefix_ratio=0.5,
        seq_len=64) had a near-certain repeated token in the prefix."""
        p = prefix_duplicate_probability(vocab_size=32, prefix_len=32)
        assert p > 0.99

    def test_current_defaults_are_reasonably_well_posed(self) -> None:
        """vocab_size=2048, prefix_len=32 (current --vocab-size default)
        should sit under the warn threshold."""
        p = prefix_duplicate_probability(vocab_size=2048, prefix_len=32)
        assert p < 0.3


class TestPrefixAmbiguityWarning:
    def test_warns_when_collision_probability_is_high(
        self, caplog: "logging.LogCaptureFixture"
    ) -> None:
        with caplog.at_level(logging.WARNING):
            make_repeated_token_data(vocab_size=8, seq_len=16, num_train=4, num_val=2, seed=0)
        assert any("Prefix ambiguity" in r.message for r in caplog.records)

    def test_no_warning_when_well_posed(self, caplog: "logging.LogCaptureFixture") -> None:
        with caplog.at_level(logging.WARNING):
            make_repeated_token_data(vocab_size=4096, seq_len=16, num_train=4, num_val=2, seed=0)
        assert not any("Prefix ambiguity" in r.message for r in caplog.records)


class TestKComposition:
    """Falsification tests for the K-composition detector (Micro-Phase 11,
    a duplicate head read through the query). The detector must find a hand-constructed
    L0 duplicate-token head + L1 K-composition chain, and must return null
    on random patterns, self-attention, and wrong offsets."""

    @staticmethod
    def _onehot_attn(keys: list) -> torch.Tensor:
        """Build a (1, 1, S, S) 1-hot attention stack: query q attends to
        key keys[q]. Causal (no attending to the future)."""
        S = len(keys)
        probs = torch.zeros(1, 1, S, S)
        for q, k in enumerate(keys):
            probs[0, 0, q, k] = 1.0
        return probs

    def test_detects_hand_built_chain(self) -> None:
        """L0 attends to q-2 (a 'previous occurrence'), L1 attends to
        prev+1 = q-1: the detector must score this ~1.0."""
        S = 8
        p0 = self._onehot_attn([0] + [q - 2 for q in range(1, S)])
        p1 = self._onehot_attn([0, 0] + [q - 1 for q in range(2, S)])
        scores = k_composition_scores(p0, p1)
        assert scores[0, 0] > 0.9, f"Expected ~1.0, got {scores[0, 0]:.3f}"

    def test_rejects_self_attention(self) -> None:
        """L1 attending to itself would trivially score 1.0 on a prev=q-1
        pattern; the self-attention guard must exclude it."""
        S = 8
        p0 = self._onehot_attn([0] + [q - 1 for q in range(1, S)])
        p1 = self._onehot_attn([0] + [q for q in range(1, S)])  # self
        scores = k_composition_scores(p0, p1)
        assert scores[0, 0] < 0.1, f"Self-attention should score ~0, got {scores[0, 0]:.3f}"

    def test_rejects_wrong_offset(self) -> None:
        """L1 attending to prev+2 instead of prev+1 must score low."""
        S = 10
        p0 = self._onehot_attn([0] + [q - 3 for q in range(1, S)])
        p1 = self._onehot_attn([0, 0, 0] + [q - 1 for q in range(3, S)])  # prev+2
        scores = k_composition_scores(p0, p1)
        assert scores[0, 0] < 0.1, f"Wrong offset should score ~0, got {scores[0, 0]:.3f}"

    def test_rejects_random_patterns(self) -> None:
        """Uniformly random attention must score at the uniform baseline
        (1/S per cell), not trigger the detector."""
        torch.manual_seed(0)
        S = 16
        p0 = torch.ones(1, 1, S, S) / S
        p1 = torch.ones(1, 1, S, S) / S
        scores = k_composition_scores(p0, p1)
        assert abs(scores[0, 0] - 1.0 / S) < 0.02, (
            f"Uniform patterns should score ~1/S, got {scores[0, 0]:.3f}"
        )

    def test_scores_device_tensors(self) -> None:
        """The detector must work on non-CPU tensors.

        exp6's compute_k_composition_scores collects patterns on CPU and then
        moves them to the run device before scoring, so on a GPU run the
        tensors arriving here are cuda tensors — and `.numpy()` on a cuda
        tensor raises TypeError. The CPU path took `.to(DEVICE)` as a no-op,
        so every planted test passed while the first capstone kernel on
        Kaggle died in exactly this call. Gated on cuda: the regression is
        GPU-only by construction, and this repo's CI is CPU-only.
        """
        if not torch.cuda.is_available():
            pytest.skip("cuda unavailable — the GPU path is verified on Kaggle/Colab runs")
        S = 8
        p0 = self._onehot_attn([0] + [q - 2 for q in range(1, S)]).cuda()
        p1 = self._onehot_attn([0, 0] + [q - 1 for q in range(2, S)]).cuda()
        scores = k_composition_scores(p0, p1)
        assert scores[0, 0] > 0.9, (
            f"the hand-built chain must score ~1.0 on device tensors too, got {scores[0, 0]:.3f}"
        )

    def test_diagnose_returns_both_steps(self) -> None:
        """diagnose_induction_formation must report Step 1 and Step 2
        independently on a hand-built two-layer stack."""
        S = 8
        p0 = self._onehot_attn([0] + [q - 2 for q in range(1, S)])
        p1 = self._onehot_attn([0, 0] + [q - 1 for q in range(2, S)])
        diag = diagnose_induction_formation([p0, p1])
        assert diag["best_l0_head"] == 0
        assert diag["best_l1_head"] == 0
        assert diag["step2_k_composition"] > 0.9
        assert diag["l0_peakedness"] > 0.9

    def test_diagnose_on_tiny_trained_model(self) -> None:
        """End-to-end smoke: the diagnostic runs on a real (tiny) trained
        model and returns the full report structure."""
        torch.manual_seed(0)
        model = AttentionOnlyTransformer(
            vocab_size=16, d_model=16, n_layers=2, n_heads=2, max_seq_len=16
        )
        train, val = make_repeated_token_data(
            vocab_size=16, seq_len=12, num_train=32, num_val=16, seed=0
        )
        train_loader = DataLoader(train, batch_size=8)
        val_loader = DataLoader(val, batch_size=8)
        train_model(
            model=model,
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=2,
            lr=1e-3,
            weight_decay=0.0,
            seed=0,
        )
        model.eval()
        collected: list[list] = [[], []]
        with torch.no_grad():
            for x, _ in val_loader:
                _, attn = model(x, record_attn=True)
                for layer_idx, pat in enumerate(attn):
                    collected[layer_idx].append(pat)
                break
        all_patterns = [torch.cat(c, dim=0) for c in collected]
        diag = diagnose_induction_formation(all_patterns)
        assert set(diag) >= {
            "step1_l0_duplicate_mass",
            "l0_peakedness",
            "step2_k_composition",
            "best_l0_head",
            "best_l1_head",
        }
        assert len(diag["step1_l0_duplicate_mass"]) == 2


class TestFreshBatches:
    """Tests for train_model's fresh_batches_fn (Micro-Phase 8) — resampling
    sequences every epoch instead of reshuffling one fixed set, to test
    whether the fixed dataset let the model memorize specific sequences."""

    def test_fresh_batches_fn_called_once_per_epoch(self) -> None:
        model = AttentionOnlyTransformer(
            vocab_size=8, d_model=8, n_layers=1, n_heads=2, max_seq_len=8
        )
        dataset, val_dataset = make_repeated_token_data(
            vocab_size=8, seq_len=8, num_train=8, num_val=8, seed=0
        )
        placeholder_loader = DataLoader(dataset, batch_size=4)
        val_loader = DataLoader(val_dataset, batch_size=4)

        calls: list[int] = []

        def fresh_fn(epoch: int) -> DataLoader:
            calls.append(epoch)
            ds, _ = make_repeated_token_data(
                vocab_size=8, seq_len=8, num_train=8, num_val=1, seed=100 + epoch
            )
            return DataLoader(ds, batch_size=4, shuffle=True)

        train_model(
            model=model,
            train_loader=placeholder_loader,
            val_loader=val_loader,
            epochs=3,
            lr=1e-3,
            weight_decay=0.0,
            seed=0,
            fresh_batches_fn=fresh_fn,
        )
        assert calls == [0, 1, 2]

    def test_without_fresh_batches_training_still_works(self) -> None:
        model = AttentionOnlyTransformer(
            vocab_size=8, d_model=8, n_layers=1, n_heads=2, max_seq_len=8
        )
        dataset, val_dataset = make_repeated_token_data(
            vocab_size=8, seq_len=8, num_train=8, num_val=8, seed=0
        )
        train_loader = DataLoader(dataset, batch_size=4)
        val_loader = DataLoader(val_dataset, batch_size=4)

        history = train_model(
            model=model,
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=2,
            lr=1e-3,
            weight_decay=0.0,
            seed=0,
        )
        assert len(history["train_loss"]) == 2


class TestCheckpointResume:
    """Falsification tests for Micro-Phase 12's checkpoint/resume: a resumed
    run must be *indistinguishable* from one that never stopped (same model,
    same history, same RNG-drawn batches). The 2026-08-06 audit found the
    Rung 1 `--standard` domino had died with no process, no log, and no
    checkpoint — 17 hours of compute lost invisibly; these tests pin the
    behaviour that makes a killed run a pause instead of a loss."""

    ARGS_DEFAULTS = dict(
        vocab_size=256,
        seq_len=16,
        d_model=24,
        n_layers=2,
        n_heads=4,
        num_train=256,
        batch_size=32,
    )

    @staticmethod
    def _args(**overrides):
        from types import SimpleNamespace

        defaults = dict(TestCheckpointResume.ARGS_DEFAULTS)
        defaults.update(overrides)
        return SimpleNamespace(**defaults)

    @staticmethod
    def _fresh_batches(args, seed=0):
        from src.experiments.exp1_induction_heads import _make_fresh_batches_fn

        return _make_fresh_batches_fn(args, seed)

    @staticmethod
    def _model(args):
        return AttentionOnlyTransformer(
            vocab_size=args.vocab_size,
            d_model=args.d_model,
            n_layers=args.n_layers,
            n_heads=args.n_heads,
            max_seq_len=args.seq_len,
        )

    @staticmethod
    def _initial_state(args):
        """Snapshot the initial weights of a freshly constructed model. Both
        sides of a resume comparison must start from *identical* weights —
        constructing two models independently gives them different random
        inits, which would make even an uninterrupted comparison diverge."""
        import copy

        return copy.deepcopy(TestCheckpointResume._model(args).state_dict())

    @staticmethod
    def _model_from(state):
        args = TestCheckpointResume._args()
        model = TestCheckpointResume._model(args)
        model.load_state_dict(state)
        return model

    @staticmethod
    def _loaders(args):
        train, val = make_repeated_token_data(
            vocab_size=args.vocab_size,
            seq_len=args.seq_len,
            num_train=args.num_train,
            num_val=8,
            seed=0,
        )
        return (
            DataLoader(train, batch_size=args.batch_size, shuffle=True),
            DataLoader(val, batch_size=args.batch_size, shuffle=False),
        )

    def test_resume_matches_uninterrupted(self, tmp_path) -> None:
        """Interrupt at epoch 3, resume to end: every history curve must equal
        the uninterrupted run's exactly (the RNG snapshot guarantees it draws
        the identical fresh batches in the identical order)."""
        import numpy as np

        args = self._args()
        tl, vl = self._loaders(args)
        state = self._initial_state(args)

        full_hist = train_model(
            self._model_from(state),
            tl,
            vl,
            epochs=8,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
        )

        broken_model = self._model_from(state)
        train_model(
            broken_model,
            tl,
            vl,
            epochs=3,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
            checkpoint_dir=str(tmp_path),
            checkpoint_every=1,
            schedule_epochs=8,  # partial run: anneal LR over the full 8-epoch horizon
        )
        resumed_hist = train_model(
            broken_model,
            tl,
            vl,
            epochs=8,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
            resume_from=str(checkpoint_path_for_seed(str(tmp_path), "exp1", 0)),
        )

        assert len(resumed_hist["train_loss"]) == 8
        for key in full_hist:
            np.testing.assert_allclose(
                resumed_hist[key], full_hist[key], err_msg=f"history[{key}] diverged"
            )

    def test_resume_twice_matches_uninterrupted(self, tmp_path) -> None:
        """Two consecutive interruptions (checkpoints at epoch 1 and 3) must
        still converge to exactly the uninterrupted run."""
        import numpy as np

        args = self._args()
        tl, vl = self._loaders(args)
        state = self._initial_state(args)

        full_hist = train_model(
            self._model_from(state),
            tl,
            vl,
            epochs=8,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
        )

        broken = self._model_from(state)
        train_model(
            broken,
            tl,
            vl,
            epochs=4,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
            checkpoint_dir=str(tmp_path),
            checkpoint_every=2,
            schedule_epochs=8,
        )
        resumed_hist = train_model(
            broken,
            tl,
            vl,
            epochs=8,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
            resume_from=str(checkpoint_path_for_seed(str(tmp_path), "exp1", 0)),
        )
        for key in full_hist:
            np.testing.assert_allclose(
                resumed_hist[key], full_hist[key], err_msg=f"history[{key}] diverged"
            )

    def test_resume_missing_checkpoint_starts_fresh(self, tmp_path) -> None:
        """An explicit resume path that does not exist must not crash or part
        train — it falls back to a fresh full run, with the full history."""
        args = self._args()
        tl, vl = self._loaders(args)
        hist = train_model(
            self._model_from(self._initial_state(args)),
            tl,
            vl,
            epochs=2,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
            resume_from=str(tmp_path / "does_not_exist.pt"),
        )
        assert len(hist["val_acc"]) == 2

    def test_resume_refuses_checkpoint_from_another_commit(self, tmp_path) -> None:
        """Resuming from a checkpoint written by a different commit must fail
        rather than attributing the resumed run to the wrong instrument."""
        import pytest

        args = self._args()
        tl, vl = self._loaders(args)

        # Train a full checkpoint first (writes git_sha of this commit).
        train_model(
            self._model_from(self._initial_state(args)),
            tl,
            vl,
            epochs=2,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
            checkpoint_dir=str(tmp_path),
            checkpoint_every=1,
        )
        ckpt = tmp_path / "exp1_checkpoint_seed0.pt"

        # Rewrite the checkpoint's git_sha to simulate a different commit.
        import shutil

        shutil.copy(ckpt, tmp_path / "foreign_checkpoint.pt")
        state = torch.load(tmp_path / "foreign_checkpoint.pt")
        state["git_sha"] = "deadbeef"
        torch.save(state, tmp_path / "foreign_checkpoint.pt")

        with pytest.raises(SystemExit, match="was written at deadbeef"):
            train_model(
                self._model_from(self._initial_state(args)),
                tl,
                vl,
                epochs=4,
                lr=1e-3,
                weight_decay=0.1,
                seed=0,
                fresh_batches_fn=self._fresh_batches(args),
                resume_from=str(tmp_path / "foreign_checkpoint.pt"),
                expected_git_sha="cafebab",
            )

    def test_resume_refuses_checkpoint_of_another_seed(self, tmp_path) -> None:
        """Resuming from another seed's checkpoint must fail."""
        import pytest

        args = self._args()
        tl, vl = self._loaders(args)

        train_model(
            self._model_from(self._initial_state(args)),
            tl,
            vl,
            epochs=2,
            lr=1e-3,
            weight_decay=0.1,
            seed=0,
            fresh_batches_fn=self._fresh_batches(args),
            checkpoint_dir=str(tmp_path),
            checkpoint_every=1,
        )
        ckpt = tmp_path / "exp1_checkpoint_seed0.pt"
        state = torch.load(ckpt)
        state["seed"] = 7
        torch.save(state, ckpt)

        with pytest.raises(SystemExit, match="holds model seed 7"):
            train_model(
                self._model_from(self._initial_state(args)),
                tl,
                vl,
                epochs=4,
                lr=1e-3,
                weight_decay=0.1,
                seed=0,
                fresh_batches_fn=self._fresh_batches(args),
                resume_from=str(ckpt),
            )


class TestEarlyStopAndCheckpoint:
    """The early stop, the stop rule, and the checkpoint it must leave behind.

    The 2026-10-19 GPU run found all three of these the hard way: the stop
    fired at epoch 100 while the rolling checkpoint was written every 250
    epochs, so the checkpoint the confirmation produced did not exist and the
    Rung 4 step had nothing to load. The rules are pinned here so the cascade
    cannot break again silently.
    """

    @staticmethod
    def _planted_model():
        """An attention-only model with a first-layer copy head planted.

        The head attends to `q - (L-1)`, the copy offset of the data the
        detector reads (L = seq_len/2, the generator's layout), so the
        detector confirms it on the mass alone (the first layer has no
        earlier layer to compose with) — exactly the object the "any" stop
        rule fires on and the "mechanism" rule does not.
        """
        from src.models.attention_only_transformer import AttentionOnlyTransformer

        torch.manual_seed(0)
        vocab, seq_len, d_model = 64, 16, 16
        prefix_len = seq_len // 2
        model = AttentionOnlyTransformer(
            vocab_size=vocab, d_model=d_model, n_layers=2, n_heads=1, max_seq_len=seq_len
        )
        with torch.no_grad():
            model.embed.weight.zero_()
            model.pos_embed.weight.copy_(torch.eye(model.pos_embed.num_embeddings, d_model))
            block = model.blocks[0]
            w_q = torch.zeros(d_model, d_model)
            for i in range(prefix_len - 1, model.pos_embed.num_embeddings):
                w_q[i - (prefix_len - 1), i] = 8.0
            w_q[0, 0] = 8.0
            block.W_Q.weight.copy_(w_q)
            block.W_K.weight.copy_(torch.eye(d_model))
        return model, vocab, seq_len

    @staticmethod
    def _loaders(vocab: int, seq_len: int):
        train, val = make_repeated_token_data(
            vocab_size=vocab, seq_len=seq_len, num_train=16, num_val=8, seed=0
        )
        return (
            DataLoader(train, batch_size=8, shuffle=True),
            DataLoader(val, batch_size=8, shuffle=False),
        )

    def test_stop_rule_any_fires_on_a_first_layer_copy_head(self) -> None:
        model, vocab, seq_len = self._planted_model()
        train_loader, val_loader = self._loaders(vocab, seq_len)
        history = train_model(
            model=model,
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=6,
            lr=0.0,  # keep the planted weights planted
            weight_decay=0.0,
            seed=0,
            detect_every=1,
            stop_on_confirmed=True,
            stop_rule="any",
        )
        assert history["confirmed_epoch"] == 2.0, (
            "the stop must fire on the second consecutive confirmation"
        )
        assert len(history["val_acc"]) == 2, "the run must stop at the confirmation"

    def test_stop_rule_mechanism_ignores_a_first_layer_copy_head(self) -> None:
        """A first-layer copy head is not the two-step circuit.

        The model confirms one on the mass alone, but with the mechanism
        rule the run must continue to the full budget — stopping there would
        answer a different question than the rung asks.
        """
        model, vocab, seq_len = self._planted_model()
        train_loader, val_loader = self._loaders(vocab, seq_len)
        history = train_model(
            model=model,
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=6,
            lr=0.0,
            weight_decay=0.0,
            seed=0,
            detect_every=1,
            stop_on_confirmed=True,
            stop_rule="mechanism",
        )
        assert history["confirmed_epoch"] == -1.0, "the mechanism rule must not fire"
        assert len(history["val_acc"]) == 6, "the run must run its full budget"

    def test_the_confirmation_point_writes_the_checkpoint(self, tmp_path) -> None:
        """The checkpoint the cascade loads must exist even when the stop
        fires before the first `checkpoint_every` boundary."""
        model, vocab, seq_len = self._planted_model()
        train_loader, val_loader = self._loaders(vocab, seq_len)
        history = train_model(
            model=model,
            train_loader=train_loader,
            val_loader=val_loader,
            epochs=6,
            lr=0.0,
            weight_decay=0.0,
            seed=0,
            detect_every=1,
            stop_on_confirmed=True,
            stop_rule="any",
            checkpoint_dir=str(tmp_path),
            checkpoint_every=1000,  # never reached on its own
        )
        assert history["confirmed_epoch"] == 2.0
        ckpt = tmp_path / "exp1_checkpoint_seed0.pt"
        assert ckpt.exists(), "the confirmation point must write the checkpoint"


class TestConfigPresets:
    """The named presets are pinned configs; a silent preset regression is a
    run with the wrong shape. Extracted from main() so this is checkable
    without training."""

    @staticmethod
    def _args(*argv: str) -> argparse.Namespace:
        return build_parser().parse_args(list(argv))

    def test_defaults_are_untouched(self) -> None:
        args = self._args()
        apply_config_presets(args)
        assert args.standard is False
        assert args.scale is None
        assert args.d_model == 64  # the parser default, no preset applied

    def test_scale_standard_matches_standard_flag(self) -> None:
        via_flag = self._args("--standard")
        via_scale = self._args("--scale", "standard")
        apply_config_presets(via_flag)
        apply_config_presets(via_scale)
        for key in (
            "vocab_size",
            "seq_len",
            "d_model",
            "n_layers",
            "n_heads",
            "epochs",
            "num_train",
            "batch_size",
            "fresh_batches",
            "checkpoint_every",
            "save_model",
            "save_manifest",
        ):
            assert getattr(via_scale, key) == getattr(via_flag, key), (
                f"--scale standard disagrees with --standard on {key}"
            )

    def test_scale_large_sets_scaled_gpu_config(self) -> None:
        args = self._args("--scale", "large")
        apply_config_presets(args)
        assert args.vocab_size == 2048
        assert args.seq_len == 128
        assert args.d_model == 256
        assert (args.n_layers, args.n_heads) == (4, 8)
        assert args.epochs == 1500
        assert args.num_train == 16384
        assert args.batch_size == 128
        assert args.fresh_batches is True
        assert args.checkpoint_every == 500  # stateful by default
        assert args.save_model is True and args.save_manifest is True

    def test_scale_large_differs_from_standard(self) -> None:
        args = self._args("--scale", "large")
        apply_config_presets(args)
        assert (args.d_model, args.seq_len, args.n_layers) != (64, 64, 2)

    def test_conflicting_presets_are_rejected(self) -> None:
        import pytest

        with pytest.raises(SystemExit):
            apply_config_presets(self._args("--standard", "--scale", "large"))

    def test_scale_large_respects_explicit_checkpoint_interval(self) -> None:
        args = self._args("--scale", "large", "--checkpoint-every", "100")
        apply_config_presets(args)
        assert args.checkpoint_every == 100

    def test_the_content_standard_is_the_standard_config_with_a_smaller_vocab(self) -> None:
        """The 2026-10-22 amendment, pinned.

        The periodic task's 2048 answered a constraint the content task does
        not have (its prefix is sampled with replacement, its key is not), and
        the standard-geometry CPU probe was still at the uniform prediction
        after 400 epochs at 2048. Everything else is the standard config.
        """
        args = self._args("--content-standard")
        apply_config_presets(args)
        assert args.vocab_size == 256
        assert args.task == "variable"
        assert args.seq_len == 64
        assert args.d_model == 64
        assert (args.n_layers, args.n_heads) == (2, 4)
        assert args.epochs == 3000
        assert args.num_train == 8192
        assert args.batch_size == 64
        assert args.fresh_batches is True
        assert args.checkpoint_every == 250
        assert args.save_manifest is True

    def test_the_content_standard_cannot_be_combined_with_another_preset(self) -> None:
        for other in (("--standard",), ("--quick",), ("--scale", "large")):
            with pytest.raises(SystemExit):
                args = self._args("--content-standard", *other)
                apply_config_presets(args)

    def test_the_content_standard_is_not_the_periodic_standard(self) -> None:
        standard = self._args("--standard")
        content = self._args("--content-standard")
        apply_config_presets(standard)
        apply_config_presets(content)
        assert content.vocab_size != standard.vocab_size
        for key in (
            "seq_len",
            "d_model",
            "n_layers",
            "n_heads",
            "epochs",
            "num_train",
            "batch_size",
        ):
            assert getattr(content, key) == getattr(standard, key)


class TestTheCircuitReport:
    """The secondary, circuit-level report of the copy mechanism.

    The per-head screen cannot see a copy that is spread over several heads,
    so Rung 1 measures the circuit as a whole: the aggregate content mass,
    the group ablation and the single-head ablations next to it. The report
    is secondary — the seven frozen criteria still decide the verdict.
    """

    def _setup(self):
        from src.experiments.induction_detection import detect_from_loader
        from src.experiments.induction_tasks import TaskSpec, task_datasets

        spec = TaskSpec.variable(
            vocab_size=32, seq_len=24, key_len=12, copy_blocks=2, copy_block_len=3
        )
        _train, val = task_datasets(spec, 32, 32, seed=5)
        loader = DataLoader(val, batch_size=16, shuffle=False)
        model = AttentionOnlyTransformer(
            vocab_size=32, d_model=16, n_layers=2, n_heads=2, max_seq_len=24
        )
        report, _patterns, tokens = detect_from_loader(model, loader, task="variable")
        return model, loader, report, tokens

    def test_the_report_is_empty_on_the_periodic_task(self) -> None:
        """On the periodic task the content key and the fixed offset coincide:
        there is no contrast to measure."""
        from src.experiments.exp1_induction_heads import _circuit_report

        model, loader, report, tokens = self._setup()
        assert (
            _circuit_report(model, loader, report, tokens, "periodic", {"copy_accuracy": 0.1}) == {}
        )

    def test_the_report_carries_the_mechanism_fields(self) -> None:
        from src.experiments.exp1_induction_heads import _circuit_report

        model, loader, report, tokens = self._setup()
        metrics = _circuit_report(model, loader, report, tokens, "variable", {"copy_accuracy": 0.1})
        always_keys = (
            "content_mass_total",
            "content_mass_top_share",
            "content_mass_heads_for_80pct",
            "offset_mass_total",
            "n_candidate_heads",
            "exploratory_group_size",
            "content_mass_excess",
            "content_mass_ratio",
            "dla_content_minus_offset",
            "dla_observed_logit_diff",
            "mechanism_kind",
        )
        for key in always_keys:
            assert key in metrics, f"{key} missing from the circuit report"
            assert isinstance(metrics[key], float), f"{key} is not a float"
        # The causal-ablation keys exist only when there is at least one
        # candidate; otherwise they are absent (never a fabricated 0.0).
        causal_keys = (
            "group_ablation_drop",
            "max_single_ablation_drop",
            "mean_single_ablation_drop",
            "exploratory_group_ablation_drop",
        )
        n_candidates = int(metrics.get("n_candidate_heads", 0))
        if n_candidates > 0:
            for key in causal_keys:
                assert key in metrics, f"{key} is missing although there are candidates"
                assert isinstance(metrics[key], float)
        else:
            for key in causal_keys:
                assert key not in metrics, f"{key} must be absent without candidates"

    def test_no_candidates_omits_causal_zeros(self) -> None:
        """Without candidates the causal-ablation keys are absent: they are
        not 0.0, which would read as a measurement."""
        from unittest import mock

        from src.experiments.exp1_induction_heads import _circuit_report

        model, loader, report, tokens = self._setup()
        with mock.patch(
            "src.experiments.exp1_induction_heads.candidate_heads", return_value=[]
        ):
            metrics = _circuit_report(
                model, loader, report, tokens, "variable", {"copy_accuracy": 0.1}
            )
        assert metrics["n_candidate_heads"] == 0.0
        for key in (
            "group_ablation_drop",
            "max_single_ablation_drop",
            "mean_single_ablation_drop",
            "exploratory_group_ablation_drop",
        ):
            assert key not in metrics, f"{key} must be absent without candidates"

    def test_no_confirmed_head_does_not_fabricate_an_ablation_zero(self) -> None:
        """An empty confirmed set has no mean ablation drop: absent, not 0.0."""
        from src.experiments.exp1_induction_heads import _seed_metrics

        model, loader, report, tokens = self._setup()
        history = {"val_acc": [0.5], "confirmed_epoch": -1.0}
        diagnosis = {"step1_l0_duplicate_mass": [0.1], "step2_k_composition": 0.2}
        metrics = _seed_metrics(
            model,
            loader,
            history,
            [[], []],
            diagnosis,
            report,
            None,
            {"copy_accuracy": 0.1},
            tokens,
            "variable",
        )
        assert "mean_ablation_drop" not in metrics
        assert "mean_copy_ablation_drop" not in metrics

    def test_the_group_ablation_restores_the_heads(self) -> None:
        """A leaked mask would ablate those heads for the rest of the run."""
        from src.experiments.exp1_induction_heads import causal_ablation_group

        model, loader, _report, _tokens = self._setup()
        causal_ablation_group(model, loader, [(0, 0), (1, 1)], restrict_to_copy=True)
        for block in model.blocks:
            assert block.head_mask is None

    def test_the_single_head_ablation_restores_the_head(self) -> None:
        from src.experiments.exp1_induction_heads import causal_ablation

        model, loader, _report, _tokens = self._setup()
        causal_ablation(model, loader, 0, 1, restrict_to_copy=True)
        for block in model.blocks:
            assert block.head_mask is None


class TestTheConfirmedContentMass:
    """Criterion 1-2 read the pre-registration's number, not the screen's peak.

    The pre-registration says "content_mass of the confirmed head". The
    screen's ``peak_content_mass`` is the best head *on the screen*, which
    can be an unconfirmed one: using it would let a head the detector
    rejected carry the verdict. ``_confirmed_content_mass`` is the number
    the criteria read, and it is absent - not 0.0 - when nothing is
    confirmed.
    """

    class _Report:
        def __init__(self, masses):
            self.masses = masses
            self.screen_count = 2
            self.peak_offset_mass = 0.15
            self.confirmed = [[], []]

        def peak(self, name: str) -> float:
            masses = self.masses.get(name, [])
            return max(
                (float(layer.max()) for layer in masses if layer.numel()),
                default=0.0,
            )

    def _report(self):
        # 2 layers, 2 heads; each layer is (n_heads, queries, keys).
        # Layer 0 head 0 is the weak confirmed head, layer 0 head 1 is a
        # strong unconfirmed one.
        return self._Report(
            {
                "content": [
                    torch.tensor(
                        [
                            [[0.20, 0.0], [0.0, 0.0]],
                            [[0.95, 0.0], [0.0, 0.0]],
                        ]
                    ),
                    torch.zeros(2, 2, 2),
                ]
            }
        )

    def test_it_reads_the_confirmed_head_not_the_screen_peak(self) -> None:
        from src.experiments.exp1_induction_heads import _confirmed_content_mass

        report = self._report()
        assert _confirmed_content_mass(report, [[0], []]) == pytest.approx(0.20)

    def test_it_takes_the_strongest_confirmed_head(self) -> None:
        from src.experiments.exp1_induction_heads import _confirmed_content_mass

        report = self._report()
        assert _confirmed_content_mass(report, [[0, 1], []]) == pytest.approx(0.95)

    def test_no_confirmed_head_is_none_not_zero(self) -> None:
        from src.experiments.exp1_induction_heads import _confirmed_content_mass

        assert _confirmed_content_mass(self._report(), [[], []]) is None

    def test_no_report_is_none(self) -> None:
        from src.experiments.exp1_induction_heads import _confirmed_content_mass

        assert _confirmed_content_mass(None, [[0], []]) is None

    def test_it_is_omitted_from_the_seed_metrics_when_unconfirmed(self) -> None:
        from src.experiments.exp1_induction_heads import _seed_metrics

        report = self._report()
        metrics = _seed_metrics(
            model=None,
            val_loader=None,
            history={"val_acc": [0.5], "confirmed_epoch": -1.0},
            induction_heads=[[], []],
            diagnosis={"step1_l0_duplicate_mass": [0.1], "step2_k_composition": 0.2},
            report=report,
            probe=None,
            copy_stats={"copy_accuracy": 0.1},
            tokens=None,
            task="periodic",
        )
        assert "confirmed_content_mass" not in metrics

    def test_it_is_recorded_when_a_head_is_confirmed(self) -> None:
        from src.experiments.exp1_induction_heads import _headline_metrics

        report = self._report()
        metrics = _headline_metrics(
            {"val_acc": [0.5], "confirmed_epoch": 3.0},
            [[0], []],
            {"step1_l0_duplicate_mass": [0.1], "step2_k_composition": 0.2},
            report=report,
            copy_stats={"copy_accuracy": 0.1},
        )
        assert metrics["confirmed_content_mass"] == pytest.approx(0.20)
        assert metrics["peak_content_mass"] == pytest.approx(0.95)


class TestThePerSeedRecoveryManifest:
    """A dead GPU session must keep the seeds it already finished."""

    def _args(self, tmp_path, **overrides):
        args = build_parser().parse_args(
            [
                "--seeds",
                "0,1,2",
                "--manifest-path",
                str(tmp_path / "run.json"),
            ]
        )
        for key, value in overrides.items():
            setattr(args, key, value)
        return args

    def test_it_writes_one_complete_manifest_per_seed(self, tmp_path) -> None:
        from src.experiments.exp1_induction_heads import _write_seed_manifest
        from src.results import ResultsManifest, per_seed_manifest_path

        args = self._args(tmp_path)
        metrics = {"copy_accuracy": 0.5, "confirmed_content_mass": 0.4}
        path = _write_seed_manifest(args, 1, metrics, 12.5)
        assert path == per_seed_manifest_path(tmp_path / "run.json", 1)
        manifest = ResultsManifest.load(path)
        assert manifest.seeds == [1]
        assert manifest.per_seed_metrics == [metrics]
        assert manifest.aggregate["copy_accuracy"]["mean"] == 0.5
        assert "recovery artifact" in (manifest.notes or "")

    def test_the_manifest_args_exclude_the_seed_controls(self) -> None:
        from src.experiments.exp1_induction_heads import _manifest_args

        args = self._args(Path("results"))
        recorded = _manifest_args(args)
        assert "seeds" not in recorded
        assert "seed" not in recorded
        assert recorded["manifest_path"].endswith("run.json")

    def test_the_recorded_config_does_not_change_with_the_seed(self) -> None:
        """A per-seed record must not claim the parser's default seed.

        The old ``args.seed`` (42) sat next to ``seeds: [0, 1, 2]`` and
        ``merge_manifests`` compared it as if it were config. The seed a seed
        was actually run under lives in ``seeds``, so two namespaces that
        differ only in ``seed`` must record the same config.
        """
        from src.experiments.exp1_induction_heads import _manifest_args

        first = self._args(Path("results"))
        second = self._args(Path("results"))
        second.seed = 7
        assert _manifest_args(first) == _manifest_args(second)


class TestTheSeedMetricsCheckpointMetadata:
    def test_train_model_writes_seed_and_task_into_the_checkpoint(self, tmp_path) -> None:
        """exp4 refuses a checkpoint whose seed or task it cannot verify."""
        from src.experiments.checkpointing import load_training_checkpoint

        model = AttentionOnlyTransformer(
            vocab_size=8, d_model=8, n_layers=1, n_heads=2, max_seq_len=8
        )
        x = torch.randint(0, 8, (16, 8))
        y = torch.randint(0, 8, (16, 8))
        loader = DataLoader(list(zip(x, y)), batch_size=8)
        history = train_model(
            model=model,
            train_loader=loader,
            val_loader=loader,
            epochs=2,
            lr=0.0,
            weight_decay=0.0,
            seed=5,
            checkpoint_dir=str(tmp_path),
            checkpoint_every=1,
            task="variable",
        )
        assert history is not None
        state = load_training_checkpoint(tmp_path / "exp1_checkpoint_seed5.pt")
        assert state is not None
        assert state["seed"] == 5
        assert state["task"] == "variable"
        assert state["arch"]["n_heads"] == 2

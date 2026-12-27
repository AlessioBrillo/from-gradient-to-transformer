---
tags: [type/proof, phase/3, state/review]
authorship: user
---

# Gate Proof: Gradient Flow and Architecture Design

## Claim
I can trace gradient flow through a deep network, diagnose vanishing/exploding gradients, and explain why architectural innovations (residual connections, normalization, attention) solve the fundamental bottlenecks of RNNs and plain deep networks.

## Proof: Three architectures, one analysis

### 1. Deep MLP — the baseline problem
```text
x = relu(W1 @ x + b1)
x = relu(W2 @ x + b2)
...
x = relu(W10 @ x + b10)
```
Gradient at the output hₖ of layer k: ∂L/∂hₖ = (Wₖ₊₁ᵀ Dₖ₊₁) (Wₖ₊₂ᵀ Dₖ₊₂) … (W₁₀ᵀ D₁₀) · ∂L/∂h₁₀
- Dⱼ = diag(relu'(zⱼ)) — sparse mask, ~half the entries are 0
- Product of up to 10 matrices → its size grows or shrinks geometrically unless each factor keeps norms about equal,
  which is what He initialization aims at

### 2. RNN — sequential depth compounds the problem
Same analysis but T steps (T = 50, 100, 200):
- ∂L/∂hₜ = Πₖ₌ₜ₊₁ᵀ (W_hᵀ · diag(tanh'(zₖ))) · ∂L/∂h_T
- tanh' is at most 1 (tanh'(0) = 1, tanh'(±2) ≈ 0.07); it is the sigmoid whose derivative is at most 0.25
- The same W_h is applied T times: singular values below 1 make the gradient vanish, and values above 1 can make it explode
- **Solution**: gradient clipping + orthogonal initialization + LSTM gates

### 3. Transformer — the fix
Residual connections: `xₖ₊₁ = xₖ + F(xₖ)`
- Gradient: ∂L/∂xₖ = ∂L/∂xₙ · Πⱼ₌ₖ₊₁ⁿ (I + ∂Fⱼ/∂xⱼ)
- One term of the product is the identity: part of the gradient reaches every layer without passing through the others
- LayerNorm keeps the input of each F at the same scale, so ∂Fⱼ/∂xⱼ does not grow with depth

### 4. CNN — controlled locality
- Each conv layer's Jacobian is a **banded** matrix (local connectivity)
- Receptive field grows linearly with depth, not multiplicatively
- Sharing weights does not protect the gradient: a deep CNN without residual connections degrades like a deep MLP,
  which is why ResNets were introduced
- Pooling creates hard nonlinearities (max is piecewise linear, gradient passes through argmax)

### Side by side

| Architecture | What the gradient passes through | What happens as it gets deeper | Parallel over positions? |
|---|---|---|---|
| Plain MLP (10 layers) | 10 different matrices | depends on the initialization | Yes |
| RNN (50 steps) | the same matrix 50 times | vanishes or explodes | No |
| Transformer (6 blocks) | identity plus a correction, 6 times | a direct path always exists | Yes |
| CNN (10 conv layers) | 10 banded matrices | like the MLP, unless residual | Yes |

> **Corrected 2026-12-27.** The table gave gradient norms (0.001, NaN, 1.0, 0.1) that no run had measured. They are removed.

## Reflection
- Residual connections are the single most impactful architectural innovation since backprop — they made very deep networks trainable.
- The RNN bottleneck is why attention exists: fixed-size hidden state can't retain all past info.
- CNNs solve a different problem (local pattern detection) than transformers (global dependency modeling) — the architectures are complementary, not competing.

## Links

- [[vault/01_foundations/proofs/chain-rule-and-gradient-check]] — foundational chain rule derivation that underpins every gradient flow analysis in this proof.
- [[vault/04_nlp_and_transformers/notes/qk-ov-circuits]] — the residual connections that solve vanishing gradients are the same pathway through which QK/OV circuits compose across layers.

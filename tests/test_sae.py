"""Smoke tests for the sparse autoencoder experiment (Rung 5)."""

from pathlib import Path

import torch
from torch.utils.data import DataLoader, TensorDataset

from src.experiments.exp5_sae_dashboard import (
    ActivationGenerator,
    SparseAutoencoder,
    analyze_features,
    build_parser,
    evaluate_reconstruction,
    harvest_activations_from_checkpoint,
    resample_dead_features,
)
from src.models.attention_only_transformer import AttentionOnlyTransformer
from src.reproducibility import set_seed


class TestSparseAutoencoder:
    """Test the SAE implementation."""

    def test_shape(self) -> None:
        """SAE should reconstruct input shape."""
        sae = SparseAutoencoder(d_model=32, n_features=128)
        x = torch.randn(8, 32)
        recon, latent = sae(x)
        assert recon.shape == (8, 32), f"Expected (8, 32), got {recon.shape}"
        assert latent.shape == (8, 128), f"Expected (8, 128), got {latent.shape}"

    def test_sparsity(self) -> None:
        """Latent should be sparse (many zeros from ReLU)."""
        sae = SparseAutoencoder(d_model=32, n_features=128)
        x = torch.randn(32, 32)
        _, latent = sae(x)
        sparsity = (latent == 0).float().mean().item()
        assert sparsity > 0.3, f"Expected >30% zeros, got {sparsity:.1%}"

    def test_gradient_flows(self) -> None:
        """Loss should backpropagate through SAE."""
        sae = SparseAutoencoder(d_model=32, n_features=128)
        x = torch.randn(8, 32)
        recon, latent = sae(x)
        l2 = ((recon - x) ** 2).mean()
        l1 = latent.abs().sum(dim=-1).mean()
        loss = l2 + 1e-3 * l1
        loss.backward()
        assert sae.encoder.weight.grad is not None
        assert not torch.isnan(sae.encoder.weight.grad).any()

    def test_decoder_normalization(self) -> None:
        """Decoder columns should be unit norm after _normalize_decoder."""
        sae = SparseAutoencoder(d_model=32, n_features=128)
        norms = sae.decoder.weight.norm(dim=0)
        assert torch.allclose(norms, torch.ones_like(norms), atol=1e-5)


class TestActivationGenerator:
    """Test the synthetic activation generator."""

    def test_shapes(self) -> None:
        """Generator should produce (n_samples, d_model) activations."""
        gen = ActivationGenerator(d_model=32, n_true_features=10, seed=42)
        activations, features = gen.generate(100)
        assert activations.shape == (100, 32)
        assert features.shape == (100, 10)


class TestAnalyzeFeatures:
    """Correctness tests for the dead-feature and sparsity accounting the
    2026-08-01 fixed-threshold fix depends on (see exp5's analyze_features
    docstring for the size-dependence bug it replaced)."""

    def test_dead_and_never_fires_counts(self) -> None:
        model = SparseAutoencoder(d_model=4, n_features=4)
        feature_activations = torch.zeros(1000, 4)
        feature_activations[:, 0] = 1.0  # fires 100% -> alive
        feature_activations[:200, 1] = 1.0  # fires 20% -> alive
        # features 2 and 3 stay all-zero -> dead AND never_fires
        dummy_dataset = TensorDataset(torch.zeros(1, 4), torch.zeros(1, 4))

        result = analyze_features(model, dummy_dataset, feature_activations=feature_activations)

        assert result["total_features"] == 4
        assert result["never_fires"] == 2
        assert result["dead_features"] == 2
        assert result["dead_rate"] == 0.5
        assert result["feature_frequency"][0] == 1.0
        assert abs(result["feature_frequency"][1] - 0.2) < 1e-6

    def test_l0_sparsity_matches_known_active_count(self) -> None:
        model = SparseAutoencoder(d_model=4, n_features=6)
        feature_activations = torch.zeros(10, 6)
        feature_activations[:, :3] = 1.0  # exactly 3 active features/sample
        dummy_dataset = TensorDataset(torch.zeros(1, 4), torch.zeros(1, 4))

        result = analyze_features(model, dummy_dataset, feature_activations=feature_activations)
        assert result["l0_sparsity"] == 3.0

    def test_dead_threshold_is_fixed_not_size_scaled(self) -> None:
        """A feature firing at 5e-5 sits ABOVE the old size-scaled threshold
        at n_features=10000 (1/(10*10000) = 1e-5 — the old code called this
        'alive') but BELOW the current fixed 1e-4 threshold (correctly
        'dead' now) — the exact boundary the 2026-08-01 fix moved. Uses a
        1-column tensor rather than a real (n_samples, 10000) activation
        matrix — only `model.n_features` needs to be large, not the tensor
        analyze_features actually receives here."""
        model = SparseAutoencoder(d_model=4, n_features=10000)
        n_samples = 20000
        feature_activations = torch.zeros(n_samples, 1)
        feature_activations[0, 0] = 1.0  # freq = 1/20000 = 5e-5
        dummy_dataset = TensorDataset(torch.zeros(1, 4), torch.zeros(1, 4))

        result = analyze_features(model, dummy_dataset, feature_activations=feature_activations)
        old_scaled_threshold = 1.0 / (10 * model.n_features)  # = 1e-5

        assert result["dead_threshold"] == 1e-4
        assert result["feature_frequency"][0] > old_scaled_threshold  # old code: alive
        assert result["feature_frequency"][0] < result["dead_threshold"]  # new code: dead


class TestEvaluateReconstruction:
    """Correctness tests for the MSE/FVE metrics Rung 5's headline 97.2%
    FVE number is computed from."""

    class _IdentityModel(torch.nn.Module):
        d_model = 4

        def forward(self, x: torch.Tensor) -> tuple:
            return x, x

    class _MeanPredictorModel(torch.nn.Module):
        d_model = 4

        def __init__(self, mean: torch.Tensor) -> None:
            super().__init__()
            self.mean = mean

        def forward(self, x: torch.Tensor) -> tuple:
            return self.mean.expand_as(x), x

    def test_perfect_reconstruction_gives_fve_one_mse_zero(self) -> None:
        loader = DataLoader(TensorDataset(torch.randn(32, 4), torch.zeros(32, 4)), batch_size=8)
        result = evaluate_reconstruction(self._IdentityModel(), loader)
        assert abs(result["mse"]) < 1e-10
        assert abs(result["fve"] - 1.0) < 1e-6

    def test_predicting_the_mean_gives_fve_zero(self) -> None:
        x = torch.randn(64, 4)
        loader = DataLoader(TensorDataset(x, torch.zeros(64, 4)), batch_size=64)
        model = self._MeanPredictorModel(mean=x.mean(dim=0))
        result = evaluate_reconstruction(model, loader)
        assert abs(result["fve"]) < 1e-4


class TestHarvestActivationsFromCheckpoint:
    """End-to-end test for --activations-from: train a tiny real
    induction-heads checkpoint, save it, then harvest activations from it
    exactly as the CLI path does."""

    def test_harvests_real_shaped_activations(self, tmp_path: Path) -> None:
        vocab_size, seq_len, d_model, n_layers, n_heads = 8, 8, 8, 1, 2
        model = AttentionOnlyTransformer(
            vocab_size=vocab_size,
            d_model=d_model,
            n_layers=n_layers,
            n_heads=n_heads,
            max_seq_len=seq_len,
        )
        checkpoint_path = tmp_path / "tiny_checkpoint.pt"
        torch.save(model.state_dict(), checkpoint_path)

        activations = harvest_activations_from_checkpoint(
            checkpoint_path=checkpoint_path,
            vocab_size=vocab_size,
            seq_len=seq_len,
            d_model=d_model,
            n_layers=n_layers,
            n_heads=n_heads,
            num_samples=50,
            seed=0,
        )

        assert activations.shape == (50, d_model)
        assert not torch.isnan(activations).any()

    def test_harvests_from_rolling_resume_checkpoint(self, tmp_path: Path) -> None:
        """A rolling resume checkpoint (what `--seeds` runs actually leave on
        disk: a dict with model/optimizer/scheduler/rng_state/history) must be
        harvestable exactly like the plain state_dict `--save-model` writes.

        This is the format gap that made the Rung 1 -> Rung 5 cascade
        impossible: `run_single_seed` (the `--seeds` path) never calls
        --save-model, so the only per-seed artifact is the rolling checkpoint
        at checkpoints/<prefix>_checkpoint_seed<N>.pt. Before the fix,
        `load_state_dict` on that dict raised and the real-activation SAE
        could only ever run on a single-seed model.
        """
        vocab_size, seq_len, d_model, n_layers, n_heads = 8, 8, 8, 1, 2
        model = AttentionOnlyTransformer(
            vocab_size=vocab_size,
            d_model=d_model,
            n_layers=n_layers,
            n_heads=n_heads,
            max_seq_len=seq_len,
        )
        rolling = {
            "epoch": 42,
            "model": model.state_dict(),
            "optimizer": {},
            "scheduler": {},
            "rng_state": None,
            "history": {"val_acc": [0.5]},
        }
        checkpoint_path = tmp_path / "exp1_checkpoint_seed0.pt"
        torch.save(rolling, checkpoint_path)

        activations = harvest_activations_from_checkpoint(
            checkpoint_path=checkpoint_path,
            vocab_size=vocab_size,
            seq_len=seq_len,
            d_model=d_model,
            n_layers=n_layers,
            n_heads=n_heads,
            num_samples=50,
            seed=0,
        )

        assert activations.shape == (50, d_model)
        assert not torch.isnan(activations).any()

    def test_wrong_architecture_raises(self, tmp_path: Path) -> None:
        model = AttentionOnlyTransformer(
            vocab_size=16, d_model=8, n_layers=1, n_heads=2, max_seq_len=16
        )
        checkpoint_path = tmp_path / "tiny_checkpoint.pt"
        torch.save(model.state_dict(), checkpoint_path)

        import pytest

        with pytest.raises(RuntimeError):
            harvest_activations_from_checkpoint(
                checkpoint_path=checkpoint_path,
                vocab_size=8,
                seq_len=8,
                d_model=16,  # mismatched -- state dict won't load
                n_layers=1,
                n_heads=2,
                num_samples=10,
                seed=0,
            )


def test_manifest_path_flag_exists() -> None:
    """The --seeds branch reads args.manifest_path; before the flag
    existed, `exp5 --seeds 42` crashed with AttributeError — found by the
    remote-notebook contract lint (2026-10-13), not by a run. The
    real-activation cascade run needs to route its manifest off the
    flagship file."""
    args = build_parser().parse_args(
        ["--seeds", "42", "--manifest-path", "results/probe_exp5.json"]
    )
    assert args.manifest_path == "results/probe_exp5.json"
    assert build_parser().parse_args(["--seeds", "42"]).manifest_path is None


class TestTheSAEProvenance:
    """The SAE number must be traceable to the model whose stream it read.

    Rung 5's FVE is a claim about *a model*: a manifest that does not name
    the checkpoint, its seed, epoch and commit cannot support it.
    """

    def _rolling(self, tmp_path, **fields):
        model = AttentionOnlyTransformer(
            vocab_size=16, d_model=8, n_layers=1, n_heads=2, max_seq_len=16
        )
        state = {
            "epoch": 41,
            "model": model.state_dict(),
            "optimizer": {},
            "scheduler": {},
            "rng_state": None,
            "history": {},
            "seed": 0,
            "task": "variable",
            "git_sha": "abc1234",
            "git_dirty": False,
            "arch": {
                "vocab_size": 16,
                "d_model": 8,
                "n_layers": 1,
                "n_heads": 2,
                "max_seq_len": 16,
            },
        }
        state.update(fields)
        path = tmp_path / "exp1_checkpoint_seed0.pt"
        torch.save(state, path)
        return path

    def test_the_parser_has_a_source_model_seed_flag(self) -> None:
        args = build_parser().parse_args(
            ["--activations-from", "ckpt.pt", "--source-model-seed", "2"]
        )
        assert args.source_model_seed == 2

    def test_provenance_records_the_rolling_checkpoint(self, tmp_path) -> None:
        from src.experiments.exp5_sae_dashboard import checkpoint_provenance

        provenance = checkpoint_provenance(self._rolling(tmp_path))
        assert provenance["format"] == "rolling"
        assert provenance["seed"] == 0
        assert provenance["epoch"] == 42
        assert provenance["task"] == "variable"
        assert provenance["git_sha"] == "abc1234"
        assert provenance["git_dirty"] is False
        assert provenance["arch"]["d_model"] == 8

    def test_provenance_does_not_invent_facts_for_a_state_dict(self, tmp_path) -> None:
        from src.experiments.exp5_sae_dashboard import checkpoint_provenance

        model = AttentionOnlyTransformer(
            vocab_size=16, d_model=8, n_layers=1, n_heads=2, max_seq_len=16
        )
        path = tmp_path / "plain.pt"
        torch.save(model.state_dict(), path)
        provenance = checkpoint_provenance(path)
        assert provenance["format"] == "state_dict"
        assert provenance["seed"] is None
        assert provenance["git_sha"] == "unknown"
        assert provenance["git_dirty"] is True

    def test_a_checkpoint_from_another_model_seed_is_refused(self, tmp_path) -> None:
        import pytest

        path = self._rolling(tmp_path, seed=1)
        with pytest.raises(SystemExit, match="holds model seed 1"):
            harvest_activations_from_checkpoint(
                checkpoint_path=path,
                vocab_size=16,
                seq_len=16,
                d_model=8,
                n_layers=1,
                n_heads=2,
                num_samples=10,
                seed=0,
                task="variable",
                source_model_seed=0,
            )

    def test_a_checkpoint_of_another_task_is_refused(self, tmp_path) -> None:
        import pytest

        path = self._rolling(tmp_path, task="periodic")
        with pytest.raises(SystemExit, match="trained on the 'periodic' task"):
            harvest_activations_from_checkpoint(
                checkpoint_path=path,
                vocab_size=16,
                seq_len=16,
                d_model=8,
                n_layers=1,
                n_heads=2,
                num_samples=10,
                seed=0,
                task="variable",
                source_model_seed=0,
            )

    def test_the_matching_seed_and_task_are_accepted(self, tmp_path) -> None:
        path = self._rolling(tmp_path)
        activations = harvest_activations_from_checkpoint(
            checkpoint_path=path,
            vocab_size=16,
            seq_len=16,
            d_model=8,
            n_layers=1,
            n_heads=2,
            num_samples=10,
            seed=0,
            task="variable",
            source_model_seed=0,
        )
        assert activations.shape == (10, 8)

    def test_a_checkpoint_from_another_commit_is_refused(self, tmp_path) -> None:
        import pytest

        path = self._rolling(tmp_path, git_sha="abc1234")
        with pytest.raises(SystemExit, match="was written at abc1234"):
            harvest_activations_from_checkpoint(
                checkpoint_path=path,
                vocab_size=16,
                seq_len=16,
                d_model=8,
                n_layers=1,
                n_heads=2,
                num_samples=10,
                seed=0,
                task="variable",
                source_model_seed=0,
                source_git_sha="deadbeef",
            )

    def test_a_stale_checkpoint_epoch_is_refused(self, tmp_path) -> None:
        import pytest

        path = self._rolling(tmp_path, epoch=5)  # checkpoint says epoch 6
        with pytest.raises(SystemExit, match="is epoch 6, but expected 2"):
            harvest_activations_from_checkpoint(
                checkpoint_path=path,
                vocab_size=16,
                seq_len=16,
                d_model=8,
                n_layers=1,
                n_heads=2,
                num_samples=10,
                seed=0,
                task="variable",
                source_model_seed=0,
                source_epochs=2,
            )

    def test_a_dirty_checkpoint_is_warned_but_not_refused(self, tmp_path) -> None:
        """exp5 logs a warning on a dirty tree but still trains (the remote
        pinner is the hard refusal for dirty manifests)."""
        import logging

        path = self._rolling(tmp_path, git_dirty=True)
        records: list[str] = []

        class Handler(logging.Handler):
            def emit(self, record: logging.LogRecord) -> None:
                records.append(record.getMessage())

        handler = Handler()
        logger = logging.getLogger("src.experiments.checkpointing")
        logger.addHandler(handler)
        try:
            activations = harvest_activations_from_checkpoint(
                checkpoint_path=path,
                vocab_size=16,
                seq_len=16,
                d_model=8,
                n_layers=1,
                n_heads=2,
                num_samples=10,
                seed=0,
                task="variable",
                source_model_seed=0,
            )
        finally:
            logger.removeHandler(handler)
        assert activations.shape == (10, 8)
        assert any("dirty" in r.lower() for r in records)


class TestDeadFeatureResampling:
    """ADR-0043."""

    def test_only_dead_features_change_and_they_then_fire(self) -> None:
        set_seed(0)
        data = torch.randn(512, 16)
        sae = SparseAutoencoder(d_model=16, n_features=8)
        with torch.no_grad():
            sae.encoder.bias[[2, 5]] = -100.0  # never fire
        optimizer = torch.optim.Adam(sae.parameters(), lr=1e-3)
        sae(data)[0].pow(2).mean().backward()
        optimizer.step()
        sae._normalize_decoder()
        frequency = (sae.get_feature_activations(data) > 1e-6).float().mean(dim=0)
        before = sae.encoder.weight.detach().clone()

        assert resample_dead_features(sae, optimizer, data, frequency) == 2

        live = [0, 1, 3, 4, 6, 7]
        assert torch.equal(sae.encoder.weight[live], before[live])
        assert (sae.get_feature_activations(data)[:, [2, 5]] > 0).any(dim=0).all()
        assert torch.allclose(sae.decoder.weight.norm(dim=0), torch.ones(8), atol=1e-5)
        assert not optimizer.state[sae.encoder.weight]["exp_avg"][[2, 5]].any()

    def test_training_with_resampling_is_off_by_default(self) -> None:
        assert build_parser().parse_args([]).resample_dead_every == 0


def test_batched_loader_draws_the_same_batches_as_a_shuffled_loader() -> None:
    """The faster loader must not change a recorded run: same batches, same RNG afterwards."""
    from torch.utils.data import DataLoader, TensorDataset

    from src.experiments.exp5_sae_dashboard import batched_loader

    data = TensorDataset(torch.randn(103, 4), torch.zeros(103, 1))
    seen = []
    for make in (lambda: DataLoader(data, batch_size=10, shuffle=True),
                 lambda: batched_loader(data, 10)):
        torch.manual_seed(7)
        loader = make()
        seen.append(([x for _ in range(3) for x, _ in loader], torch.get_rng_state()))
    assert len(seen[0][0]) == len(seen[1][0]) == 33
    assert all(torch.equal(a, b) for a, b in zip(seen[0][0], seen[1][0]))
    assert torch.equal(seen[0][1], seen[1][1])

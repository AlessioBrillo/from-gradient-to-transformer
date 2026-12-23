"""Batch loading for small in-memory datasets."""

from typing import Any

from torch.utils.data import BatchSampler, DataLoader, RandomSampler, TensorDataset


def batched_loader(dataset: TensorDataset, batch_size: int) -> DataLoader[Any]:
    """The batches of ``DataLoader(dataset, batch_size, shuffle=True)``, bit for bit, but fetched
    by one tensor index each instead of one Python call per sample."""
    sampler = BatchSampler(RandomSampler(dataset), batch_size, drop_last=False)
    return DataLoader(dataset, sampler=sampler, batch_size=None)

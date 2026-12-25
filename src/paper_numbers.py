r"""The measured numbers of the papers, checked against the run records.

In the LaTeX source a measured number is written with its origin:

    \measured{0.642}{gpt2_l9h6_paths:L9H6_direct:mean:neg}

LaTeX prints the first argument. This module compares it with the record, at the precision shown:
`results/<name>.json`, metric, then `mean`, `std`, `min`, `max` or `seed<N>`, and optionally `neg`
(sign flipped) or `pct` (times 100).

    python -m src.paper_numbers           # exit 1 if a number is not what its record says
    python -m src.paper_numbers --write   # rewrite the numbers from the records
"""

from __future__ import annotations

import argparse
import json
import re
from collections.abc import Sequence
from functools import lru_cache
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
PAPERS = sorted((REPO_ROOT / "portfolio" / "paper").glob("*.tex"))
MEASURED = re.compile(r"\\measured\{([^{}]*)\}\{([^{}]*)\}")


@lru_cache(maxsize=None)
def _record(name: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(
        (REPO_ROOT / "results" / f"{name}.json").read_text(encoding="utf-8")
    )
    return data


def value(origin: str) -> float:
    """The number an origin names; raises KeyError or ValueError if there is none."""
    name, metric, stat, *flags = origin.split(":")
    record = _record(name)
    if stat.startswith("seed"):
        number = float(record["per_seed_metrics"][record["seeds"].index(int(stat[4:]))][metric])
    else:
        number = float(record["aggregate"][metric][stat])
    if set(flags) - {"neg", "pct"}:
        raise ValueError(f"unknown flag in {origin!r}")
    return number * (-1 if "neg" in flags else 1) * (100 if "pct" in flags else 1)


def shown(text: str, origin: str) -> str:
    """The record's number with as many decimals as `text` has."""
    decimals = len(text.partition(".")[2])
    return f"{value(origin):.{decimals}f}"


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Measured numbers of the papers")
    parser.add_argument("--write", action="store_true", help="rewrite them from the records")
    write = parser.parse_args(argv).write
    wrong, count = [], 0
    for paper in PAPERS:
        source = paper.read_bytes().decode("utf-8")
        for text, origin in MEASURED.findall(source):
            count += 1
            if shown(text, origin) != text:
                wrong.append(f"{paper.name}: {text}, but {origin} is {shown(text, origin)}")
        if write:
            new = MEASURED.sub(
                lambda m: f"\\measured{{{shown(m[1], m[2])}}}{{{m[2]}}}", source)
            paper.write_bytes(new.encode("utf-8"))
    for problem in wrong:
        print(f"paper-numbers: {'rewrote ' if write else ''}{problem}")
    print(f"paper-numbers: {count} measured numbers, {len(wrong)} different from their record")
    return int(bool(wrong) and not write)


if __name__ == "__main__":
    raise SystemExit(main())

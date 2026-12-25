"""Execute the public notebook and check that every part shows what its text says.

Its predecessor ran in CI too, and still told readers for two months that no copying head had ever
been confirmed: the test looked at the code and nobody re-read the text. So the assertions here are
on the printed results that the surrounding paragraphs rely on.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

nbformat = pytest.importorskip("nbformat")
nbclient = pytest.importorskip("nbclient")

REPO_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = REPO_ROOT / "notebooks" / "break_the_instrument.ipynb"


@pytest.fixture(scope="module")
def output() -> str:
    nb = nbformat.read(NOTEBOOK, as_version=4)
    nbclient.NotebookClient(nb, timeout=600, kernel_name="python3").execute(cwd=REPO_ROOT)
    return "\n".join(
        "".join(out.get("text", ""))
        for cell in nb.cells if cell.cell_type == "code"
        for out in cell.outputs if out.output_type == "stream"
    )


def _number(pattern: str, text: str) -> float:
    match = re.search(pattern, text)
    assert match, f"{pattern!r} not printed:\n{text}"
    return float(match.group(1))


def test_the_old_metric_calls_five_waves_dense_and_the_new_one_does_not(output: str) -> None:
    assert _number(r"old metric\):\s+(\d+) of 113", output) > 56
    assert _number(r"repaired\):\s+(\d+) of 56", output) <= 5


def test_the_old_detector_misses_a_real_head_and_passes_its_own_test(output: str) -> None:
    assert _number(r"old detector on a real induction head:\s+([\d.]+)", output) == 0.0
    assert _number(r"old unit test's head:\s+([\d.]+)", output) == 1.0
    assert _number(r"repaired detector on a real induction head:\s+([\d.]+)", output) == 1.0


def test_three_models_copy_with_three_circuits_and_the_rule_sees_one(output: str) -> None:
    assert re.findall(r"finds a circuit: (\w+)", output) == ["False", "False", "True"]
    assert all(float(x) > 95 for x in re.findall(r"copies ([\d.]+)%", output))
    assert "{'A': 'KV', 'B': 'K', 'C': 'Q'}" in output


def test_only_the_early_seed_fixes_the_weights(output: str) -> None:
    assert re.search(r"after building the model, same weights twice\?\s+False", output)
    assert re.search(r"before building the model, same weights twice\?\s+True", output)

from pathlib import Path

import pytest

from src import paper_numbers as pn


def test_every_measured_number_of_the_papers_matches_its_record() -> None:
    assert pn.main([]) == 0


def test_a_wrong_number_fails_and_write_repairs_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    paper = tmp_path / "p.tex"
    good = r"it falls by $\measured{0.642}{gpt2_l9h6_paths:L9H6_direct:mean:neg}$, 5\% here"
    paper.write_text(good.replace("0.642", "0.700"), encoding="utf-8")
    monkeypatch.setattr(pn, "PAPERS", [paper])
    assert pn.main([]) == 1
    assert pn.main(["--write"]) == 0
    assert paper.read_text(encoding="utf-8") == good and pn.main([]) == 0


def test_origins_read_seeds_percentages_and_signs() -> None:
    assert pn.shown("0.95", "copy_channels:keep_K:seed2") == "0.95"
    assert pn.shown("86", "gpt2_selfrepair_adr0048:f_name_movers:mean:pct") == "86"
    with pytest.raises(KeyError):
        pn.value("copy_channels:no_such_metric:mean")
    with pytest.raises(ValueError):
        pn.value("copy_channels:keep_K:mean:percent")

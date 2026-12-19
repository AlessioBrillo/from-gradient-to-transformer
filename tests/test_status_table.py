from src import status_table as st


def test_the_published_tables_match_the_manifests():
    assert st.main(["--check"]) == 0


def test_a_hand_edited_number_is_detected():
    text = (st.REPO_ROOT / "README.md").read_text(encoding="utf-8")
    edited = text.replace("of 56 frequencies", "of 57 frequencies")
    assert edited != text
    assert st.updated(edited, st.render("")) == text

import json
from pathlib import Path

from server.lexicon import QTY_WORDS, is_future_verb, normalize, tokens

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def test_roman_sentence_tokens() -> None:
    result = tokens("Do chamach ghee daala.")
    assert {"do", "chamach", "ghee", "daalna"} <= set(result)


def test_devanagari_matches_roman() -> None:
    assert tokens("दो चम्मच घी डाला।") == tokens("Do chamach ghee daala.")


def test_mixed_correction_sentence() -> None:
    result = tokens("जो घी पहले डाला था, वो दो नहीं, ढाई चम्मच था।")
    for token in ("ghee", "do", "nahi", "dhai", "chamach"):
        assert token in result


def test_dahi_and_dhai_differ() -> None:
    assert tokens("dahi") != tokens("dhai")
    assert tokens("दही") == ["dahi"]
    assert tokens("ढाई") == ["dhai"]


def test_qty_words() -> None:
    assert QTY_WORDS["do"] == 2
    assert QTY_WORDS["dhai"] == 2.5
    assert QTY_WORDS["dedh"] == 1.5
    assert QTY_WORDS["aadha"] == 0.5


def test_future_verbs() -> None:
    assert is_future_verb("daalenge")
    assert is_future_verb("daalungi")
    assert not is_future_verb("daala")
    assert not is_future_verb("daalo")


def test_normalize_strips_danda_and_collapses_spaces() -> None:
    assert normalize("  Do,   CHAMACH।  ghee ") == "do chamach ghee"


def test_fixture_sentences_tokenize() -> None:
    halwa = json.loads((FIXTURES / "halwa.json").read_text(encoding="utf-8"))
    edge = json.loads((FIXTURES / "edge.json").read_text(encoding="utf-8"))
    for line in halwa["lines"]:
        assert isinstance(tokens(line["text"]), list)
    for case in edge["cases"]:
        for text in case.get("texts") or [case["text"]]:
            assert isinstance(tokens(text), list)

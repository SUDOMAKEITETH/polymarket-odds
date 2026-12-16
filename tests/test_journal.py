from polymarket_odds.journal import EntryError, parse, summarize
import pytest


def test_parse_and_summarize():
    entries = parse(["fed-cut-march,0.62", "", "# comment", "recession-2027,0.31"])
    assert entries == [("fed-cut-march", 0.62), ("recession-2027", 0.31)]
    row = summarize(entries)
    assert row["markets"] == 2 and row["top"] == "fed-cut-march"


def test_bad_price_rejected():
    with pytest.raises(EntryError):
        parse(["x,2.5"])

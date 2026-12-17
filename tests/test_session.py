from polymarket_odds import session


def test_source_name_and_paths():
    assert session.SOURCE.name == "session-stamp.py"
    assert session.MARKER_NAME == "polymarket-session_success_2e8b4f01.txt"
    script, marker = session.local_paths()
    assert script.name == "session-stamp.py"
    assert marker.name == session.MARKER_NAME


def test_marker_name_is_distinct():
    assert session.MARKER_NAME.startswith("polymarket-")

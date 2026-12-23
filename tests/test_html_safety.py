from utils.html_safety import escape_html, leaderboard_html


def test_escape_html_encodes_markup():
    assert escape_html('<script>alert(1)</script>') == "&lt;script&gt;alert(1)&lt;/script&gt;"
    assert escape_html('"><img src=x onerror=alert(1)>') == (
        "&quot;&gt;&lt;img src=x onerror=alert(1)&gt;"
    )
    assert escape_html(None) == ""


def test_leaderboard_html_escapes_usernames():
    html = leaderboard_html([
        ('<img src=x onerror=alert(1)>', 90),
        ("Alice", 30),
    ])
    assert "<img" not in html
    assert "&lt;img src=x onerror=alert(1)&gt;" in html
    assert "Alice" in html
    assert "90 分鐘" in html

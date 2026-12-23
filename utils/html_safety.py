"""Escape user-controlled values before interpolating them into HTML."""
import html


def escape_html(value):
    """Return a string safe to embed in HTML text or attributes."""
    return html.escape("" if value is None else str(value), quote=True)


def leaderboard_html(leaderboard):
    """Build the leaderboard panel with every user-controlled value escaped."""
    medals = ["🥇", "🥈", "🥉"]
    rows = "".join(
        f'<div class="rank-row"><span><span class="medal">'
        f'{medals[i] if i < 3 else i + 1}</span>{escape_html(member)}</span>'
        f"<b>{escape_html(total)} 分鐘</b></div>"
        for i, (member, total) in enumerate(leaderboard)
    )
    return f'<div class="panel">{rows}</div>'

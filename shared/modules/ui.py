from stoat import SendableEmbed
from discord import Embed

def hexcolor(c):
    """Accept a Discord-style int (0x00ff88) of CSS string; return CSS string"""
    if c is None:
        return None
    if isinstance(c, int):
        return f"#{c:06x}"
    return str(c)

def embeding(os=None, title=None, description="", color=None, fields=None):
    """fields: list of (name, value) tuples, rendered as bold markdown lines."""
    body = description or None
    if fields:
        lines = [f"**{name}:** \n{value}" for name, value in fields]
        body = (body + "\n\n" if body else "") + "\n".join(lines)

    if os == "Stoat":
        return SendableEmbed(title=title, description=body, color=hexcolor(color))
    elif os == "Discord":
        return Embed(title=title, description=body, color=color)

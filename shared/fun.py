import random

def roll_die() -> int:
    return random.randint(1, 6)

def pingpong() -> str:
    return "Pong! 🏓"

def greetings(user):
    return f"Hello, {user.mention}!"
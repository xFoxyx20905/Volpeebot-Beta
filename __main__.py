import os
import asyncio
import logging

import stoat
import discord
from dotenv import load_dotenv

from core.bots import DiscordBot, StoatBot

load_dotenv()
logging.basicConfig(level=logging.INFO)

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "noToken!")
STOAT_TOKEN = os.getenv("STOAT_TOKEN", "noToken!")
PREFIX = os.getenv("COMMAND_PREFIX", "!volp ").strip() + " "

discord_bot = DiscordBot(command_prefix=PREFIX, intents=discord.Intents.all(), help_command=None)
stoat_bot = StoatBot(command_prefix=PREFIX, token=STOAT_TOKEN)

if DISCORD_TOKEN != "noToken!" and STOAT_TOKEN != "noToken!":
    async def main():
        async with asyncio.TaskGroup() as tg:
            tg.create_task(discord_bot.start(DISCORD_TOKEN))
            tg.create_task(stoat_bot.start())
else:
    raise ValueError("No token found!")

if __name__ == "__main__":
    asyncio.run(main())
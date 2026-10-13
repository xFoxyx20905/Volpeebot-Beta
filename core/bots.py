import os

from colorama import Back, Fore, Style

import stoat
from stoat.user import UserStatusEdit
from stoat import enums
from stoat.ext import commands as stoat_commands

import discord
from discord.ext import commands as discord_commands


ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
COGS_DIR = os.path.join(ROOT_DIR, "Cogs")
GEARS_DIR = os.path.join(ROOT_DIR, "Gears")

class DiscordBot(discord_commands.Bot):
    async def setup_hook(self):
        for f in sorted(os.listdir(COGS_DIR)):
            if f.endswith(".py") and not f.startswith("__"):
                ext = f"Cogs.{f[:-3]}"
                try:
                    await self.load_extension(ext)
                    print(f"(Discord) - {f[:-3]} ✅")
                except Exception as e:
                    print(f"(Discord) - {f[:-3]} ❌ ({e})")
        return await super().setup_hook()

    async def on_ready(self):
        print('✅ Online as ' + Fore.YELLOW + self.user.name + " (Discord)" + Fore.RESET + Back.RESET)
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name='🦊 in Development 🦊'))

class StoatBot(stoat_commands.Bot):
    async def setup_hook(self):
        for f in sorted(os.listdir(GEARS_DIR)):
            if f.endswith(".py") and not f.startswith("__"):
                ext = f"Gears.{f[:-3]}"
                try:
                    await self.load_extension(ext)
                    print(f"(Stoat) - {f[:-3]} ✅")
                except Exception as e:
                    print(f"(Stoat) - {f[:-3]} ❌ ({e})")
        return await super().setup_hook()

    async def on_ready(self, event: stoat.ReadyEvent):
        print(f"✅ Online as {self.me} (Stoat)")
        await self.user.edit(
            status=UserStatusEdit(text='🦊 in Development 🦊', presence=enums.Presence.focus)
        )

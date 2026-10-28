import os

from colorama import Back, Fore, Style

import stoat
from stoat.user import UserStatusEdit
from stoat import enums
from stoat.ext import commands as stoat_commands

import discord
from discord.ext import commands as discord_commands

import shared.utilities.jsondata as data

ROOT_DIR = os.path.dirname(os.path.dirname(__file__))
COGS_DIR = os.path.join(ROOT_DIR, "Cogs")
GEARS_DIR = os.path.join(ROOT_DIR, "Gears")

class DiscordBot(discord_commands.Bot):
    # Suppress error on the User attribute being None since it fills up later
    user: discord.ClientUser

    async def setup_hook(self):
        records = data._load_json("help_messages.json")
        
        for root, dirs, f in sorted(os.walk(COGS_DIR)):
            for name in f:
                if name.endswith(".py") and not name.startswith("__"):
                    ext = f"{os.path.relpath(root, ROOT_DIR).replace(os.sep,".")}.{name[:-3]}"
                    try:
                        await self.load_extension(ext)
                        print(f"(Discord) - {name[:-3]} ✅")
                    except Exception as e:
                        print(f"(Discord) - {name[:-3]} ❌ ({e})")

        help = self.extensions["Cogs.utilities.help"]
        cog = self.get_cog("🔎 Help")
        map = help._makeMap(self)
        help._generate_pages(cog.os, cog.color, map)
        self.add_dynamic_items(help.HelpSelect)
        return await super().setup_hook()

    async def on_ready(self):
        print('✅ Online as ' + Fore.YELLOW + self.user.name + " (Discord)" + Fore.RESET + Back.RESET)
        await self.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name='🦊 in Development 🦊'))

class StoatBot(stoat_commands.Bot):
    async def setup_hook(self):
        for root, dirs, f in sorted(os.walk(GEARS_DIR)):
            for name in f:
                if name.endswith(".py") and not name.startswith("__"):
                    ext = f"{os.path.relpath(root, ROOT_DIR).replace(os.sep,".")}.{name[:-3]}"
                    try:
                        await self.load_extension(ext)
                        print(f"(Stoat) - {name[:-3]} ✅")
                    except Exception as e:
                        print(f"(Stoat) - {name[:-3]} ❌ ({e})")
        return await super().setup_hook()

    async def on_ready(self, event: stoat.ReadyEvent):
        print(f"✅ Online as {self.me} (Stoat)")
        await self.user.edit(
            status=UserStatusEdit(text='🦊 in Development 🦊', presence=enums.Presence.focus)
        )

from typing import Optional
from datetime import datetime
from dotenv import load_dotenv
from atproto import Client
from typing import Optional
import os
import json

import discord
from discord.ext import commands

import shared.utilities.jsondata as jd

load_dotenv()

BSKY_PASSWORD = os.getenv('BSKY_PASSWORD', "No password found")
BSKY_USERNAME = os.getenv("BSKY_USERNAME", "No username found")

class NotificationsListeners(commands.Cog):
    def __int__(self, bot):
        super().__init__()
        
        self.bot = bot
        self.posts = {}

        try:
            self.data = jd._load_json("socials.json")
            
            # Twitch data
            self.twitch_Watchlist = self.data["twitch"].get("watchlist")

            # Youtube data
            self.youtube_Watchlist = self.data["youtube"].get("channels")

            # Bluesky data
            self.bluesky_Watchlist = self.data["bluesky"].get("tracklist")
        except Exception as e:
            pass

    """@commands.Cog.listener()
    async def on_ready(self):
        self.client = Client()
        self.client.login(BSKY_USERNAME, BSKY_PASSWORD)
        if self.channelIds and not self.ping:
            self.checkBluesky.start()
            self.ping = True"""

async def setup(bot):
    pass
    await bot.add_cog(NotificationsListeners(bot)) 
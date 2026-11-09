from datetime import datetime
from dotenv import load_dotenv
from atproto import Client
import os
import json

import discord
from discord.ext import commands, tasks

import shared.utilities.jsondata as jd

load_dotenv()

BSKY_PASSWORD = os.getenv('BSKY_PASSWORD', "No password found")
BSKY_USERNAME = os.getenv("BSKY_USERNAME", "No username found")

class blueskyNotifications(commands.Cog, name="Bluesky"):
    def __init__(self, bot):
        super().__init__()

        self.bot = bot
        self.posts = {}

        try:
            self.data = jd._load_json("socials.json")
            self.watchlist = self.data.get("bluesky")
            self.channelIDs = self.watchlist.get("text_channels").get("discord")
        except Exception as e:
            pass

    @commands.command(name="bluesky", help="Set Channels where notification should be send", usage="!volp bluesky [add/list/remove] [name]")
    async def blueskysetting(self, ctx, action, channelID):

        pendingData = self.watchlist.get("text_channels").get("discord")

        channelList = []
        for channel in ctx.guild.channels:
            channelList.append(ctx.guild.get_channel(f"{channel}"))

        if action == "add":
            sanitizedChannel = channelID.strip("<").strip("#").strip(">")
            self.channelIDs.append(sanitizedChannel)
            pendingData = self.channelIDs
            jd._dump_json("socials.json", self.data)

        elif action == "list":
            for channel in channelList:
                if channel.id in self.channelIDs:

                    nameList += "\n" + f"**{channel.name}**"

            await ctx.channel.send(
                f"Current List of Auto Roles:\n{nameList}"
            )

        elif action == "remove":
            sanitizedRole = channelID.strip("<").strip("#").strip(">")
            self.autoroles.remove(sanitizedRole)

            pendingData = self.channelIDs
            jd._dump_json("role_messages.json", self.data)

        else:
            return

        if self.channelIDs and not self.ping:
            self.checkBluesky.start()
            self.ping = True
        
    @commands.Cog.listener()
    async def on_ready(self):
        self.client = Client()
        self.client.login(BSKY_USERNAME, BSKY_PASSWORD)
        if self.channelIDs and not self.ping:
            self.checkBluesky.start()
            self.ping = True

    @tasks.loop(seconds=120)
    async def checkBluesky(self):
        print(f"Bluesky Loop ping")
                
        for channelid in self.channelIDs:
            channel = self.bot.get_channel(channelid)
            if not channel:
                print(f"""
                    Discord channel not found: \n
                    {channelid}
                """)
    
            for handle in self.handles:
                data = self.client.get_author_feed(actor=self.handles[handle]['did'], filter='posts_and_author_threads', limit=5)
                feeds = data.feed
                feed_data = []
    
                for feed in feeds:
                    post_type = "repost" if (hasattr(feed, 'reason') and feed.reason is not None and feed.reason.py_type == "app.bsky.feed.defs#reasonRepost") else "post"
                    feed_data.append((
                        feed['post']['uri'],
                        feed['post']['author']['handle'],
                        post_type
                    ))
    
                if self.checkBSKY.current_loop == 0:
                    self.posts[handle] = feed_data
                    continue
                
                for uri, author, post_type in feed_data:
                    if (uri, author, post_type) not in self.posts[handle]:
                        url = f"https://bsky.app/profile/{author}/post/{uri.split('/')[-1]}"
                        message = (
                            f"<@&1079034739626885142>\n\n"
                            f"New {'Repost' if post_type == 'repost' else 'Post'} on Bluesky\n"
                            f"Go check out what **{handle}** {'reposted' if post_type == 'repost' else 'posted'}\n"
                            f"**{url}**"
                        )
                        await channel.send(message)
                
                self.posts[handle] = feed_data

async def setup(bot):
    pass
    #await bot.add_cog(blueskyNotifications(bot)) 
from typing import Optional
from datetime import datetime
from dotenv import load_dotenv
from atproto import Client
from typing import Optional
import os
import json

import discord
from discord.ext import commands, tasks

import shared.notifications.twitch_api as twitchAPI
import shared.notifications.bluesky_api as bskyAPI
import shared.notifications.youtube_api as ytAPI
import shared.utilities.jsondata as jd
import shared.modules.ui as Embed

load_dotenv()

BSKY_PASSWORD = os.getenv('BSKY_PASSWORD', "No password found")
BSKY_USERNAME = os.getenv("BSKY_USERNAME", "No username found")

class NotificationsListeners(commands.Cog):
    def __init__(self, bot):
        super().__init__()
        
        self.bot = bot
        self.bskyClient = None
        self.bskyPosts = {}
        self.ytVideos = {}

        try:
            self.data = jd._load_json("socials.json")
            
            # Twitch data
            self.twitch_Watchlist = self.data["twitch"].get("watchlist")

            # Youtube data
            self.youtube_Watchlist = self.data["youtube"].get("channels")
            for channelName in self.youtube_Watchlist:
                self.ytVideos[channelName] = self.youtube_Watchlist[channelName]["storage"]

            # Bluesky data
            self.bluesky_Watchlist = self.data["bluesky"].get("tracklist")
        except Exception as e:
            pass

    @commands.Cog.listener()
    async def on_ready(self):
        """ Remaining deactivated for now """
        twitchAPI.getAccessToken()
        
        self.bskyClient = bskyAPI.getClientLogin()
        self.checkBluesky.start()
        self.checkTwitch.start()
        self.checkYoutube.start()
        pass

    @tasks.loop(seconds=120)
    async def checkBluesky(self):
        print("Bluesky loop trigger")

        roleIds = self.data["bluesky"].get("notification_roles").get("discord")
        channelIds = self.data["bluesky"].get("text_channels").get("discord")
        channel = None
        for channelId in channelIds:
            channel = await self.bot.fetch_channel(channelId)
            if not channel:
                print(f"""
                    Discord channel not found: \n
                    {channelId}
                """)
        pings = " ".join(f"<@&{role}>" for role in roleIds)
        for handle in self.bluesky_Watchlist:
            self.bskyPosts, feed_data = bskyAPI.getPosts(self.bskyClient, self.checkBluesky, self.bluesky_Watchlist, self.bskyPosts)
            
            for uri, author, post_type in feed_data:
                if (uri, author, post_type) not in self.bskyPosts[handle]:
                    url = f"https://bsky.app/profile/{author}/post/{uri.split('/')[-1]}"
                    message = (
                        f"{pings}\n"
                        f"New {'Repost' if post_type == 'repost' else 'Post'} on Bluesky\n"
                        f"Go check out what **{handle}** is up to\n"
                        f"{url}"
                    ) 
                    await channel.send(message)

            self.bskyPosts[handle] = feed_data

    @tasks.loop(seconds=120)
    async def checkTwitch(self):
        print("Twitch loop trigger")
        
        roleIds = self.data["twitch"].get("notification_roles").get("discord")
        channelIds = self.data["twitch"].get("text_channels").get("discord")
        channel = None
        
        for channelId in channelIds:
            channel = await self.bot.fetch_channel(channelId)
            if not channel:
                print(f"""
                    Discord channel not found: \n
                    {channelId}
                """)

        notifications = twitchAPI.getNotifications(self.twitch_Watchlist)
        for notification in notifications:
            embed = discord.Embed(
                title = f'{notification["title"]}',
                url = f'https://twitch.tv/{notification["user_name"]}',
                color = discord.Color.purple(),
                description = f'**Viewers**: {notification["viewer_count"]}'
            )
            embed.set_author(name=notification['user_name'])
            embed.set_thumbnail(url=notification["profile_image_url"])
            embed.set_image(url=notification["thumbnail_url"])
            embed.timestamp = datetime.now()
            embed.set_footer(text="Twitch", icon_url='https://i.imgur.com/ZK12Fbw.png')

            pings = " ".join(f"<@&{role}>" for role in roleIds)
            message = (
                f"{pings}\n\n**{notification['user_name']}** has gone live\n"
                f"Go check it out!\n **https://twitch.tv/{notification["user_login"]}**"
            )

            await channel.send(
                message,
                embed=embed
            )

    @tasks.loop(seconds=120)
    async def checkYoutube(self):
        roleIds = self.data["youtube"].get("notification_roles").get("discord")
        channelIds = self.data["youtube"].get("text_channels").get("discord")
        channel = None
        
        for channelId in channelIds:
            channel = await self.bot.fetch_channel(channelId)
            if not channel:
                print(f"""
                    Discord channel not found: \n
                    {channelId}
                """)

        
        pings = " ".join(f"<@&{role}>" for role in roleIds)

        for channelName in self.youtube_Watchlist:
            videoIds = ytAPI.getVideos(self.checkYoutube, self.youtube_Watchlist, channelName)

            for videoId in videoIds:
                if videoId not in self.ytVideos[channelName]:
                    self.ytVideos[channelName].append(videoId)

                    url = f"https://youtu.be/{videoId}"

                    message = (
                        f"{pings}\n\nNew video up on **{channelName}**\n"
                        f"Go check it out!\n **{url}**"
                    )

                    await channel.send(message)
                else:
                    pass

            self.youtube_Watchlist[channelName]["storage"] = self.ytVideos[channelName]

        jd._dump_json("socials.json", self.data)

async def setup(bot):
    await bot.add_cog(NotificationsListeners(bot)) 
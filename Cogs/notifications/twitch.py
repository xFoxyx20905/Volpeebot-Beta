import discord
import json
import os
from discord.ext import commands, tasks
from datetime import datetime
from typing import Optional

from shared.utilities.twitch_Auth import getNotifications, getAccessToken
import shared.utilities.jsondata as jd

class twitchNotifications(commands.Cog, name="Twitch"):
    def __init__(self, bot):
        super().__init__()

        self.bot = bot
        self.ping = False
        
        try:
            self.data = jd._load_json("socials.json")

            # Twitch data
            self.twitch_Watchlist = self.data["twitch"].get("channels")
            self.twitch_ChannelIds = self.data["twitch"].get("text_channels").get("discord")
            self.twitch_RoleIds = self.data["twitch"].get("notification_roles").get("discord")
        except Exception as e:
            pass
        
    """@commands.Cog.listener()
    async def on_ready(self):
        getAccessToken()
        if self.channelIDs and not self.ping:
            self.checkTwitch.start()
            self.ping = True"""

    @tasks.loop(seconds=120)
    async def checkTwitch(self):
        print(f"Twitch Loop ping")
                
        for channelid in self.channelIDs:
            channel = self.bot.get_channel(channelid)
            if not channel:
                print(f"""
                    Discord channel not found:\n
                    {channelid}
                """)

            notifications = getNotifications(self.watchlist)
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

            await channel.send(
                f"<@&1079034830202875914>\n\n**{notification['user_name']}** has gone live\n Go check it out!\n**https://twitch.tv/{notification['user_login']}**", 
                embed=embed
            )

async def setup(bot):
    pass
    #await bot.add_cog(twitchNotifications(bot)) 
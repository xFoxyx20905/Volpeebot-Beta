import discord
import json
import os
from discord.ext import commands, tasks
from datetime import datetime

from shared.utilities.twitch_Auth import getNotifications, getAccessToken
import shared.utilities.jsondata as jd

class twitchNotifications(commands.Cog, name="Twitch"):
    def __init__(self, bot):
        super().__init__()

        self.bot = bot
        self.ping = False
        
        try:
            self.data = jd._load_json("socials.json")
            self.watchlist = self.data.get("twitch")
            self.channelIDs = self.watchlist.get("text_channels").get("discord")
        except Exception as e:
            pass

    @commands.command(name="twitch", help="Set Channels where notification should be send", usage="!volp twitch [add/list/remove] [name]")
    async def twitchsetting(self, ctx, action, channelID):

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
            self.checkTwitch.start()
            self.ping = True
        
    @commands.Cog.listener()
    async def on_ready(self):
        getAccessToken()
        if self.channelIDs and not self.ping:
            self.checkTwitch.start()
            self.ping = True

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
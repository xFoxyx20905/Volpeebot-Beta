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
            self.watchlist = self.data.get("twitch")
            self.channelIDs = self.watchlist.get("text_channels").get("discord")
        except Exception as e:
            pass

    @commands.command(name="twitch", help="Set Channels where notification should be send", usage="!volp twitch [add/list/remove] [channel/role] [name]")
    async def twitchsetting(self, ctx, action, itemtype: Optional[str] = None, item: Optional[str] = None):

        channelList = await ctx.guild.fetch_channels()
        roleList = await ctx.guild.fetch_roles()

        if action == "add":
            sanitizedType = itemtype.replace("⁠", "")
            sanitizedItem = item.strip(" ").strip("<").strip("#").strip("@").strip("&").strip(">")
            temp = False
            if sanitizedType == "channel":
                for channel in channelList:
                    if str(sanitizedItem) == str(channel.id):
                            temp = True
                            self.channelIDs.append(sanitizedItem)

                            jd._dump_json("socials.json", self.data)
                else:
                    if not temp:
                        await ctx.channel.send("Invalid Channel, maybe you made a typo or tried to add a Role?")

            elif sanitizedType == "role":
                for role in roleList:
                    if str(sanitizedItem) == str(role.id):
                        temp = True
                        self.roleIds.append(sanitizedItem)

                        jd._dump_json("socials.json", self.data)
                else:
                    if not temp:
                        await ctx.channel.send("Invalid Role, maybe you made a typo or tried to add a Channel?")

            else:
                await ctx.channel.send("No type found, please make sure to clarify if you are trying to add a channel or role")
        
        if action == "list":
            channelNames = ""
            roleNames = ""

            for channel in channelList:
                if str(channel.id) in self.channelIDs:

                    channelNames += "\n" + f"- **{channel.name}**"

            for role in roleList:
                if str(role.id) in self.roleIds:

                    roleNames += "\n" + f"- **{role.name}**"

            await ctx.channel.send(
                f"""Current List of Youtube notification channels:{channelNames}\n\nCurrent List of Youtube notification roles:{roleNames}"""
            )

        elif action == "remove":
            sanitizedType = itemtype.replace("⁠", "")
            sanitizedItem = item.strip(" ").strip("<").strip("#").strip("@").strip("&").strip(">")

            if sanitizedType == "channel": 
                self.channelIDs.remove(sanitizedItem)
                jd._dump_json("socials.json", self.data)
            elif sanitizedType == "role":
                self.roleIds.remove(sanitizedItem)
                jd._dump_json("socials.json", self.data)
            else:
                await ctx.channel.send("Channel / Role not found in List.")
            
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
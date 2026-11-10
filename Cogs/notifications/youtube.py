import discord
import json
import os
import scrapetube
from discord.ext import commands, tasks
from datetime import datetime
from typing import Optional

import shared.utilities.jsondata as jd

class youtubeNotifications(commands.Cog, name="Youtube"):
    def __init__(self, bot):

        self.bot = bot
        self.ping = False 
        self.videos = {}
        
        """try:
            #self.data = jd._load_json("socials.json")
            self.watchlist = self.data["youtube"].get("channels")
            self.channelIDs = self.data["youtube"].get("text_channels").get("discord")
            self.roleIds = self.data["youtube"].get("notification_roles").get("discord")
        except Exception as e:
            print(e)
            return"""

    @commands.command(name="youtube", help="Set Channels where notification should be send", usage="!volp youtube [add/list/remove] [channel/role] [name]")
    async def youtubesetting(self, ctx, action, itemtype: Optional[str] = None, item: Optional[str] = None):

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
            self.checkYoutube.start()
            self.ping = True
        
    """@commands.Cog.listener()
    async def on_ready(self):
        if self.channelIDs and not self.ping:
            self.checkYoutube.start()
            self.ping = True"""

    @tasks.loop(seconds=120)
    async def checkYoutube(self):
        print(f"Youtube Loop ping")
        self.watchlist.get("channels")

        for channelid in self.channelIDs:
            channel = await self.bot.fetch_channel(channelid)
            if not channel:
                print(f"""
                    Discord channel not found:\n
                    {channelid}
                """)

            for channelName in self.watchlist:
                videos = scrapetube.get_channel(channel_url=self.watchlist[channelName]["url"], limit=5)
                videoIDs = [video["videoId"] for video in videos]

                if self.checkYoutube.current_loop == 0:
                    self.videos[channelName] = videoIDs
                    continue

                for videoID in videoIDs:
                    if videoID not in self.videos[channelName]:
                        url = f"https://youtu.be/{videoID}"
                        await channel.send(
                            f"<@{role}>" for role in self.roleIds + f"\n\nNew video up on **{channelName}**\nGo check it out!\n**{url}**"
                        )

                self.videos[channelName] = videoIDs

async def setup(bot):
    pass
    #await bot.add_cog(youtubeNotifications(bot))
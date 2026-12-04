from typing import Optional

import discord
from discord.ext import commands
from discord.ext.commands import has_permissions, CheckFailure

import shared.utilities.jsondata as jd

class NotificationsCommands(commands.Cog, name="🔔 Notifications"):
    def __init__(self, bot):
        
        self.bot = bot
        self.ping = False
        
        try:
            self.data = jd._load_json("socials.json")
            self.channelIds = self.data
            self.roleIds = self.data
        except Exception as e:
            return

    @commands.command(name="notification", pass_context=True, help="Set Channels where notification should be send", usage="!volp notification [paltform] [add/list/remove] [channel/role] [name]")
    @has_permissions(manage_guild=True)
    async def setting(self, ctx, action, platform: Optional[str] = None, itemtype: Optional[str] = None, item: Optional[str] = None):
        valid_platforms = ["twitch", "youtube", "bluesky"]
        valid_actions = ["add", "list", "remove"]
        valid_tpyes = ["channel", "role"]

        channelList = await ctx.guild.fetch_channels()
        roleList = await ctx.guild.fetch_roles()
        
        sanitized_Action = action.lower()
        if sanitized_Action in valid_actions:
            if sanitized_Action != "list":
                sanitized_Platform = platform.lower()
                sanitized_Itemtype = itemtype.lower().strip("⁠")
                sanitized_Item = item.strip(" ").strip("<").strip("#").strip("@").strip("&").strip(">")

                if sanitized_Platform in valid_platforms:
                    channelIds = self.data.get(str(sanitized_Platform)).get("text_channels").get("discord")
                    roleIds = self.data.get(str(sanitized_Platform)).get("notification_roles").get("discord")
                    if sanitized_Itemtype in valid_tpyes:
                        temp = False
                        if sanitized_Action == "add":
                            if sanitized_Itemtype == "channel":
                                for channel in channelList:
                                    if str(sanitized_Item) == str(channel.id):
                                        temp = True
                                        channelIds.append(sanitized_Item)

                                        jd._dump_json("socials.json", self.data)
                                        continue
                                    
                                if not temp:
                                    await ctx.channel.send("Invalid Channel, maybe you made a typo or tried to add a Role?")

                            if sanitized_Itemtype == "role":
                                for role in roleList:
                                    if str(sanitized_Item) == str(role.id):
                                        temp = True
                                        roleIds.append(sanitized_Item)

                                        jd._dump_json("socials.json", self.data)
                                        continue

                                if not temp:
                                    await ctx.channel.send("Invalid Role, maybe you made a typo or tried to add a Channel?")

                        elif action == "remove":
                        
                            if sanitized_Itemtype == "channel": 
                                self.channelIds.remove(sanitized_Item)
                                jd._dump_json("socials.json", self.data)
                            elif sanitized_Itemtype == "role":
                                self.roleIds.remove(sanitized_Item)
                                jd._dump_json("socials.json", self.data)
                            else:
                                await ctx.channel.send("Channel / Role not found in List.")
                    else:
                        await ctx.channel.send(f"Invalid Type! You can only add / remove channels or roles")
                else:
                    await ctx.channel.send(f"Invalid Platform. Check for typos!. (Currently supported platfroms: {valid_platforms})")

            if sanitized_Action == "list":
                channelNames = ""
                roleNames = ""

                for platform in valid_platforms:
                    channelIds = self.data.get(platform).get("text_channels").get("discord")
                    roleIds = self.data.get(platform).get("notification_roles").get("discord")
                    
                    channelNames += f"\n\n**{platform}:**"
                    roleNames += f"\n\n**{platform}:**"
                    for channel in channelList:
                        if str(channel.id) in channelIds:
                        
                            channelNames += "\n" + f"- *{channel.name}*"

                    for role in roleList:
                        if str(role.id) in roleIds:
                        
                            roleNames += "\n" + f"- *{role.name}*"

                await ctx.channel.send(
                    f"Current List of Notification channels:{channelNames}\n\nCurrent List of Notification roles:{roleNames}"
                )
        else:
            await ctx.channel.send(f"Invalid Action! Use add, list or remove")

    @setting.error
    async def setting_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply("Looks like you don't have permission to use this command")

async def setup(bot):
    await bot.add_cog(NotificationsCommands(bot)) 
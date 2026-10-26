import stoat
from stoat.ext import commands
from stoat.errors import Forbidden

from typing import Optional
import numpy as np

from shared.modules.ui import hexcolor, embeding
import shared.utilities.jsondata as data

class Help(commands.Gear, name="🔎 Help"):
    def __init__(self, bot):
        self.os = "Stoat"
        self.bot = bot
        self.messages = {}
        self.bot.remove_command('help')
        self.color = hexcolor(0x3498db)
        self.pages = []

        try:
            self.data = data._load_json("help_messages.json")
            self.messages = self.data.get("Stoat")
            print(self.messages)
        except Exception as e:
            pass

    def makeMap(self):
        categoryMap = {}
        for command in self.bot.commands:
            if command.gear.qualified_name not in categoryMap:
                categoryMap[command.gear.qualified_name] = []
            categoryMap[command.gear.qualified_name].append(command)

        sortedMap = dict(sorted(categoryMap.items()))
        dictMap = {key: sorted(value, key=lambda cmd: cmd.name.lower()) for key, value in sortedMap.items()} 
        return dictMap
    
    def getPageEmbed(self, page : int):
        return self.pages[page]

    def loadPageEmbed(self):
        categoryMap = self.makeMap()
        self.pages.append(embeding(
            os=self.os, 
            title="Command Categories", 
            description="Select a category to view its commands", 
            color=self.color,
            fields=[(key, f"Amount of Commands => {len(val)}") for key, val in categoryMap.items()]
            ))

        # generate pages that are callable via react
        for category, commands in categoryMap.items():
            embed = embeding(
                os=self.os,
                title = f"{category or 'Uncategorized'} Commands",
                color = self.color,
                fields= [(cmd.name, cmd.help) for cmd in commands]
            )
            self.pages.append(embed)

        return categoryMap
    
    @commands.command(name='help', help='Help List for all commands', usage="!volp help (command name)")
    async def help(self, ctx, commandName: str = None):

        loadedData = self.data.get("Stoat")

        if commandName:
            command = self.bot.get_command(commandName.lower())
            if command: 
                embed = embeding(
                    os=self.os,
                    title = f"Help for: {command.name}",
                    description = command.help or "No description available",
                    color = self.color,
                    fields=[("Usage", f"`{command.usage}`" if command.usage else "No usage information available")]
                )
                await ctx.channel.send(embeds=[embed])
            else:
                await ctx.channel.send(f'No command found with the name "{commandName}"')
            return
        
        self.pages = []
        categoryMap = self.loadPageEmbed()
        
        #view = HelpView(self, categoryMap) !View not available on stoat
        embed = self.getPageEmbed(0)
        msg = await ctx.send(
            embeds=[embed],
            interactions=stoat.MessageInteractions(
                    reactions=[key[0] for key in categoryMap],
                    restrict_reactions=True, # only these emoji can be added
                )
        )
        loadedData[msg.id] = {"msg": {"channel_id": msg.channel_id, "message_id": msg.id}, "categories": [category for category in categoryMap], "tempmsg": {}}

        data._dump_json("help_messages.json", self.data)

    @commands.Gear.listener()
    async def on_reaction(self, event: stoat.MessageReactEvent):
        channelObj = self.bot.get_channel(event.channel_id)
        messageObj = await channelObj.fetch_message(event.message_id)

        p = self.messages.get(event.message_id)
        if not p:
            return # not one of ours

        if not self.pages:
            categoryMap = self.loadPageEmbed()

        reacts = p["categories"]
        temp_msg = p["tempmsg"]
        selpage = 0
        for react in reacts: 
            selpage += 1
            if str(event.emoji) in react:
                await messageObj.unreact(emoji=event.emoji, user=event.user_id)

                if temp_msg:
                    for msg in temp_msg:
                        msgObj = await channelObj.fetch_message(msg)
                        await msgObj.delete()
                        temp_msg.pop(msg)
                        break
                else:
                    pass
                
                embed = self.getPageEmbed(selpage)
                tempmsg = await channelObj.send(
                    embeds=[embed]
                )
                p["tempmsg"][tempmsg.id] = {"msg": {"channel_id": tempmsg.channel_id, "message_id": tempmsg.id}}

                data._dump_json("help_messages.json", self.data)
                break
            elif str(event.emoji) != next(iter(react)): # Why is this???
                pass
            else:
                await channelObj.send("Something went wrong, please reach out to the mod team D:")
        pass

async def setup(bot):
    await bot.add_gear(Help(bot))
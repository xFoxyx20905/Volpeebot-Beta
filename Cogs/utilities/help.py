import discord

from discord.ext import commands
from discord.ext.commands import has_permissions, CheckFailure
from discord.errors import Forbidden

from typing import Optional
import re

from shared.modules.ui import hexcolor, embeding
import shared.utilities.jsondata as data

global categoryMap
global pages

categoryMap = {}
pages = []

def _generate_pages(os, color, categoryMap):
    global pages
    pages = []
    pages.append(embeding(
        os=os, 
        title="Command Categories", 
        description="Select a category to view its commands", 
        color=color,
        fields=[(key, f"Amount of Commands => {len(val)}") for key, val in categoryMap.items()]
        ))
    for category, commands in categoryMap.items():
        embed = embeding(
            os=os,
            title = f"{category or 'Uncategorized'} Commands",
            color = color,
            fields= [(cmd.name, cmd.help) for cmd in commands]
        )
        pages.append(embed)
    return pages

def _get_pageEmbed(page: int):
    return pages[page]

def _makeMap(bot):
    global categoryMap
    categoryMap = {}
    for command in bot.commands:
        if command.cog_name not in categoryMap:
            categoryMap[command.cog_name] = []
        categoryMap[command.cog_name].append(command)
    sortedMap = dict(sorted(categoryMap.items()))
    categoryMap = {key: sorted(value, key=lambda cmd: cmd.name.lower()) for key, value in sortedMap.items()} 
    return categoryMap

class HelpSelect(discord.ui.DynamicItem[discord.ui.Select], template=r'persistent_help'):
    def __init__(self) -> None:
        options = []
        for index, (category, commands) in enumerate(categoryMap.items()):
            options.append(discord.SelectOption(
                label=f'{str(category[2:100])}',
                emoji=f'{str(category[:1])}',
                value=str(index)
            ))
    
        super().__init__(
            discord.ui.Select(
                custom_id="persistent_help",
                placeholder='Select a Category', 
                min_values=1, 
                max_values=1, 
                options=options
                )
            )

    @classmethod
    async def from_custom_id(cls, interaction: discord.Interaction, item: discord.ui.Select, match: re.Match[str], /):
        return cls()
    
    async def callback(self, interaction: discord.Interaction) -> None:
        selected_index = int(self.item.values[0])

        for index, (category, command) in enumerate(categoryMap.items()):
            if index == selected_index:
                await interaction.response.send_message(embed=_get_pageEmbed(index+1), ephemeral=True)

class HelpView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(HelpSelect())

class Help(commands.Cog, name="🔎 Help"):
    def __init__(self, bot):
        self.os = "Discord"
        self.bot = bot
        self.bot.remove_command('help')
        self.color = 0x3498db
        self.messages = {}
        
        try:
            self.messages = data._load_json("help_messages.json")
        except Exception as e:
            pass

    
    @commands.command(name='help', help='Help menu for all commands', usage="!volp help (command name)")
    @has_permissions(manage_guild=True)
    async def help(self, ctx, commandName : Optional[str] = None):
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
                await ctx.send(embeds=[embed])
            else:
                await ctx.send(f'No command found with the name "{commandName}"')
            return

        view = HelpView()
        embed = _get_pageEmbed(0)
        msg = await ctx.send(embed=embed, view=view)
        self.messages["Discord"][msg.id] = {"msg": {"channel_id": msg.channel.id, "message_id": msg.id}}

        data._dump_json("help_messages.json", self.messages)

    @help.error
    async def help_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply("Looks like you don't have permission to use this command")
        else:
            print(error)

async def setup(bot):
    await bot.add_cog(Help(bot)) 
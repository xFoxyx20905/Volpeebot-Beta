import stoat

from stoat.ext import commands
from stoat.errors import Forbidden
from typing import Optional

from shared.modules.ui import embed as sharedEmbed
from shared.modules.ui import hexcolor

# Stoats API currently does not enable dropdown menuing like discord
"""class HelpSelect(discord.ui.Select):
    def __init__(self, help_command, categoryMap, page):
        options = []
        for index, (category, commands) in enumerate(categoryMap.items()):
            options.append(discord.SelectOption(
                label=f'{str(category[2:100])}',
                emoji=f'{str(category[:1])}',
                value=str(index)
            ))
    
        super().__init__(placeholder='Select a Category', min_values=1, max_values=1, options=options)

        self.categoryMap = categoryMap
        self.helpCommand = help_command

    async def callback(self, interaction: discord.Interaction):
        selected_index = int(self.values[0])

        for index, (category, command) in enumerate(self.categoryMap.items()):
            if index == selected_index:
                await interaction.response.send_message(embed= self.helpCommand.getPageEmbed(index+1), ephemeral=True)

class HelpView(discord.ui.View):
    def __init__(self, help_command, categoryMap):
        super().__init__(timeout=None)

        self.help_command = help_command
        self.categoryMap = categoryMap
        self.currentPage = 0
        self.add_item(HelpSelect(self.help_command, self.categoryMap, self.currentPage))"""

class Help(commands.Gear, name="🔎 Help"):
    def __init__(self, bot):
        self.os = "Stoat"
        self.bot = bot
        self.bot.remove_command('help')
        self.color = hexcolor(0x3498db)
        self.pages = []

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
    
    @commands.command(name='help', help='Help List for all commands', usage="!volp help (command name)")
    async def help(self, ctx): # commandName: str
        """if commandName:
            command = self.bot.get_command(commandName.lower())
            if command: 
                embed = sharedEmbed(
                    os=self.os,
                    title = f"Help for: {command.name}",
                    description = command.help or "No description available",
                    color = self.color,
                    fields=[("Usage", f"`{command.usage}`" if command.usage else "No usage information available")]
                )
                await ctx.send(embeds=[embed])
            else:
                await ctx.send(f'No command found with the name "{commandName}"')
            return"""
        
        self.pages = []
        categoryMap = self.makeMap()
        self.pages.append(sharedEmbed(
            os=self.os, 
            title="Command Categories", 
            description="Select a category to view its commands", 
            color=self.color,
            fields=[(key, f"Amount of Commands => {len(val)}") for key, val in categoryMap.items()]
            ))

        # No reason to generate the pages for now
        """for category, commands in categoryMap.items():
            embed = sharedEmbed(
                os=self.os,
                title = f"{category or 'Uncategorized'} Commands",
                color = self.color,
                fields= [(cmd.name, cmd.help) for cmd in commands]
            )
            self.pages.append(embed)"""
        
        #view = HelpView(self, categoryMap) !Currently not possible in Stoat
        embed = self.getPageEmbed(0)
        await ctx.send(embeds=[embed])

async def setup(bot):
    await bot.add_gear(Help(bot))
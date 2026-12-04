import discord
from discord.ext import commands
from discord.ext.commands import has_permissions, CheckFailure

from numpy import random 

import shared.utilities.jsondata as jd

msgs = [
    "Heartfelt welcomes",
    "Hello and heartfelt welcomes",
    "G'Day",
    "just entered the Lounge :O",
    "appeared at the front desk",
    "flew past security! >:O",
    "안녕하세요 (Hello there)",
    "went straight to their bedroom?!",
    "saw the advertisment and decided to check it out <3",
    "Hello? AHHHHH welome in"
]

end_msgs = [
    "We hope you enjoy your stay here with us <3",
    "We hope you enjoy your stay :D",
    "Welcome to the lounge :)",
    "Welcome to the lounge, I hope you enjoy your stay",
    "Enjoy your stay :)",
    "Make yourself at home and have some nice drinks :D",
    "Make sure to check the community gaming room ;D",
    "Me and the staff will take care of your lugage from here :3",
    "Please let the Staff know if you need any assistant"
]

class WelcomeSelect(discord.ui.Select):
    def __init__(self, channels) -> None:
        
        try:
            self.data = jd._load_json("selections.json")
            print(self.data)
            self.welcome = self.data.get("Discord").get("WelcomeChannel")
        except Exception as e:
            print(e)

        options = []
        for channel in channels:
            if isinstance(channel, discord.channel.TextChannel):
                options = discord.SelectOption(label=channel.name, value=str(channel.id))
        super().__init__(
            placeholder="Pick a channel...",
            min_values=1,
            max_values=1,
            options=options
        )
        
    async def callback(self, interaction: discord.Interaction):
        print("Callback ping")
        selected_index = int(self.values[0])

        self.welcome.append(selected_index)

        channel = interaction.guild.get_channel(selected_index)

        jd._dump_json("selections.json", self.data)

        await interaction.response.send_message(f"Added {channel.mention} to the welcoming channel list.")

class WelcomeView(discord.ui.View):
    def __init__(self, channels):
        super().__init__(timeout=None)

        self.add_item(WelcomeSelect(channels))

class Welcome_Msg(commands.Cog, name="👋 Welcome System"):
    def __init__(self, bot):
        super().__init__()

        self.bot = bot
    
        try:
            self.welcome = jd._load_json("selections.json").get("Discord").get("WelcomeChannel")
        except Exception as e:
            print(e)

    @commands.command(name="welcome", help="Enable and setup welcome messages", usage="!volp welcome")
    @has_permissions(manage_guild=True)
    async def _welcome(self, ctx):
        channels = await ctx.guild.fetch_channels()

        embed = discord.Embed(
            title="Channel Selection",
            description=f"Please select the Channel where you'd like the Welcome messages to show up"
        )
        view = WelcomeView(channels)

        await ctx.send(embed=embed, view=view)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        random1 = random.randint(0, 10)
        random2 = random.randint(0, 10)

        msg1 = msgs[random1]
        msg2 = end_msgs[random2]

        full_message = ""
        if msg1.startswith(("Heartfelt", "Hello", "G'Day", "안녕하세요", "Hello?")):
            full_message += f"{msg1} {member.mention}"
        elif msg1.startswith(("just", "appeared", "flew", "went", "saw")):
            full_message += f"{member.mention} {msg1}"
        else:
            print("nothing happened")
        
        full_message += f"\n{msg2}"

        channel = member.guild.get_channel(self.welcome)

        await channel.send(full_message)

async def setup(bot):
    await bot.add_cog(Welcome_Msg(bot))
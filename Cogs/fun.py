from discord.ext import commands
import discord
import shared.fun as fun

from shared.modules.ui import embeding

class Fun(commands.Cog, name="🤣 Fun"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    @commands.command(name="roll")
    async def roll(self, ctx):
        """Roll a die"""
        await ctx.send(f" You rolled **{fun.roll_die()}**!")

    @commands.command(name="ping")
    async def ping(self, ctx):
        await ctx.send(fun.pingpong())

    @commands.command(name="greet")
    async def greet(self, ctx, member: discord.User):
        await ctx.send(fun.greetings(member))

    #! This is will need to be moved to dedicated Gear
    @commands.command(name="embed")
    async def embed(self, ctx):
         await ctx.send(embeds=[embeding(
              os="Discord",
              title="🏦 Bank Statement",
              color=discord.Colour.green(),
              fields=[("Wallet", "12,500 Pesos"), ('🏦 Bank', "48,000 Pesos")],
         )])

async def setup(bot):
    await bot.add_cog(Fun(bot))
from stoat.ext import commands
import stoat
import shared.fun as fun
from shared.modules.ui import embeding, hexcolor

class Fun(commands.Gear, name="🤣 Fun"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    @commands.command(name="roll", help='Rolls a 6-face dice', usage="!volp roll")
    async def roll(self, ctx):
            """Roll a die"""
            await ctx.send(f" You rolled **{fun.roll_die()}**!")

    @commands.command(name="ping")
    async def ping(self, ctx):
        await ctx.send(fun.pingpong())

    @commands.command(name="greet")
    async def greet(self, ctx, member: stoat.User):
        await ctx.send(fun.greetings(member))

    #! This is will need to be moved to dedicated Gear
    @commands.command(name="embed")
    async def embed(self, ctx):
         await ctx.send(embeds=[embeding(
              os="Stoat",
              title="🏦 Bank Statement",
              color=hexcolor(0x00ff88),
              fields=[("Wallet", "12,500 Pesos"), ("Bank", "48,000 Pesos")],
         )])

ACCEPT, DECLINE = "✅", "❌"

class Duel(commands.Gear, name="⚔️ Duel"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.pending = {} # message_id -> challenge state

    @commands.command(name="duel", help="Duel with a user of your choice", usage="!volp duel (user)")
    async def duel(self, ctx, member: stoat.User):
        msg = await ctx.send(
            f"{member.mention}, react {ACCEPT} to accept or {DECLINE} to decline.",
            interactions=stoat.MessageInteractions(
                reactions=[ACCEPT, DECLINE],
                restrict_reactions=True, # only these two emoji can be added
            )
        )
        self.pending[msg.id] = {"challenge": ctx.author, "opponent": member, "msg": msg}

    @commands.Gear.listener()
    async def on_reaction(self, event: stoat.MessageReactEvent):
        p = self.pending.get(event.message_id)
        if not p or event.user_id != p["opponent"].id:
            return # not one of ours, or wrong person reacting
        self.pending.pop(event.message_id, None)
        if str(event.emoji) == ACCEPT:
            await p["msg"].channel.send("⚔️ Duel accepted!")
        else:
            await p["msg"].channel.send("🐔 Declined")

async def setup(bot):
    await bot.add_gear(Duel(bot))

async def setup(bot):
    await bot.add_gear(Fun(bot))
    await bot.add_gear(Duel(bot))
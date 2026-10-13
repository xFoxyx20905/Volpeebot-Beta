import stoat
from stoat.ext import commands

ARTISTS, MULTILINGUAL, PET_LOVERS, MUSIC_ENTHUSIATS, TECH_GEEKS = "🎨", "🌏", "🐾", "🎧", "⌨️"

class ReactRoles(commands.Gear, name="⚜️ Reaction Roles"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.roles = {} # role_emoji -> role_id

    @commands.command(name="react-roles", help="Create a Message for handing out Roles via reacts", usage="!volp react-roles message")
    async def reactroles(self, ctx, message):
        msg = await ctx.send(
            f"{message}",
            interactions=stoat.MessageInteractions(
                reactions=[ARTISTS, MULTILINGUAL, PET_LOVERS, MUSIC_ENTHUSIATS, TECH_GEEKS],
                restrict_reactions=True, # only these two emoji can be added
            )
        )
        self.pending[msg.id] = {"role_emoji": "", "msg": msg}

    @commands.Gear.listener()
    async def on_reaction(self, event: stoat.MessageReactEvent):
        channelObj = self.bot.get_channel(event.channel_id)
        serverObj = self.bot.get_server(channelObj.server_id)
        memberInfo = await serverObj.fetch_member(event.user_id)
        
        
        roleList = memberInfo.role_ids
        print(f"List of Member roles:\n{roleList}\n\n")
        if str(event.emoji) == ARTISTS:
            roles = roleList
            memberInfo.edit(roles=roles)
            await p["msg"].channel.send("⚔️ Duel accepted!")
        else:
            await p["msg"].channel.send("🐔 Declined")

async def setup(bot):
    await bot.add_gear(ReactRoles(bot))
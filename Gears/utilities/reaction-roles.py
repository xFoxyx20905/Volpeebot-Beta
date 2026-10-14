import stoat
from stoat.ext import commands

roledict = (ARTISTS, MULTILINGUAL, PET_LOVERS, MUSIC_ENTHUSIATS, TECH_GEEKS) = {"🎨": "01M4VF5ZG8XA05BGDBA9ZMJTY4"}, {"🌏": "01M4VF6E9B91FYCTXNV62K9RQF"}, {"🐾": "01M4VF6AXKRQPBGE4DA4MN14DF"}, {"🎧": "01M4VF6E9B91FYCTXNV62K9RQF"}, {"⌨️": ""}

class ReactRoles(commands.Gear, name="⚜️ Reaction Roles"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.message = {} # message_id

    @commands.command(name="react-roles", help="Create a Message for handing out Roles via reacts", usage="!volp react-roles message")
    async def reactroles(self, ctx, message):
        msg = await ctx.send(
            f"{message}",
            interactions=stoat.MessageInteractions(
                reactions=[emoji for category in roledict for emoji in category],
                restrict_reactions=True, # only these two emoji can be added
            )
        )
        self.message[msg.id] = {"msg": msg}

    @commands.Gear.listener()
    async def on_reaction(self, event: stoat.MessageReactEvent):
        channelObj = self.bot.get_channel(event.channel_id)
        serverObj = self.bot.get_server(channelObj.server_id)
        memberInfo = await serverObj.fetch_member(event.user_id)
        
        p = self.message.get(event.message_id)
        if not p:
            return # not one of ours
        #self.message.pop(event.message_id, None)

        roleList = memberInfo.role_ids
        for react in roledict:
            if str(event.emoji) == next(iter(react)):
                role = react.get(str(event.emoji))
                roleList.append(str(role))
                await memberInfo.edit(roles=roleList)
                break
            else:
                await p["msg"].channel.send("You didnt get very far")
        
        """elif str(event.emoji) == next(iter(MULTILINGUAL)):
            role = MULTILINGUAL.get(str(event.emoji))
            roleList.append(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!")
        elif str(event.emoji) == next(iter(PET_LOVERS)):
            role = PET_LOVERS.get(str(event.emoji))
            roleList.append(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!"
        elif str(event.emoji) == next(iter(MUSIC_ENTHUSIATS)):
            role = MUSIC_ENTHUSIATS.get(str(event.emoji))
            roleList.append(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!")
        elif str(event.emoji) == next(iter(TECH_GEEKS)):
            role = TECH_GEEKS.get(str(event.emoji))
            roleList.append(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!")"""
        
    
    @commands.Gear.listener()
    async def on_reaction_remove(self, event: stoat.MessageUnreactEvent):
        channelObj = self.bot.get_channel(event.channel_id)
        serverObj = self.bot.get_server(channelObj.server_id)
        memberInfo = await serverObj.fetch_member(event.user_id)
        
        p = self.message.get(event.message_id)
        if not p:
            return # not one of ours
        #self.message.pop(event.message_id, None)

        roleList = memberInfo.role_ids
        for react in roledict:
            if str(event.emoji) == next(iter(react)):
                role = react.get(str(event.emoji))
                roleList.append(str(role))
                await memberInfo.edit(roles=roleList)
                break
            else:
                await p["msg"].channel.send("You didnt get very far")
        
        """if str(event.emoji) == next(iter(ARTISTS)):
            role = ARTISTS.get(str(event.emoji))
            roleList.remove(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!")
        elif str(event.emoji) == next(iter(MULTILINGUAL)):
            role = MULTILINGUAL.get(str(event.emoji))
            roleList.remove(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!")
        elif str(event.emoji) == next(iter(PET_LOVERS)):
            role = PET_LOVERS.get(str(event.emoji))
            roleList.remove(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!"
        elif str(event.emoji) == next(iter(MUSIC_ENTHUSIATS)):
            role = MUSIC_ENTHUSIATS.get(str(event.emoji))
            roleList.remove(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!")
        elif str(event.emoji) == next(iter(TECH_GEEKS)):
            role = TECH_GEEKS.get(str(event.emoji))
            roleList.remove(str(role))
            await memberInfo.edit(roles=roleList)
            #await p["msg"].channel.send("⚔️ Duel accepted!")"""

async def setup(bot):
    await bot.add_gear(ReactRoles(bot))
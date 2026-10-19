import stoat
from stoat.ext import commands

from typing import Optional

class ReactRoles(commands.Gear, name="⚜️ Reaction Roles"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.setup_messages = {} # setup message id
        self.role_messages = {} # message_id
        self.rolesList = [] # dictionaries with all server roles

    # Helper Functions
    async def _handle_setup_reaction(self, event):
        # handle role-to-emoji mapping
        finishSetup = False

        authorized = self.setup_messages.get(event.message_id)
        if not authorized or event.user_id != authorized["author_id"]:
            return # not someone who is allowed to react

        progress = self.setup_messages[str(event.message_id)]
        for role in self.rolesList:
            if str(event.emoji) == "⏭️":
                progress["pending_roles"].remove(role)
                await progress["msg"].unreact(emoji=event.emoji, user=event.user_id)

                if progress["pending_roles"]:
                    await progress["msg"].edit(
                        content=f"Add a reaction to associate with the role\n### {self.rolesList[0].name}"
                    )          
                else:
                    finishSetup = True
                break
            elif str(event.emoji) not in progress["collected"] and str(event.emoji) != "⏭️":
                prep = {f"{str(event.emoji)}": [role.id, role.name]}

                progress["collected"].update(prep)
                progress["pending_roles"].remove(role)

                if progress["pending_roles"]:
                    await progress["msg"].edit(
                        content=f"Add a reaction to associate with the role\n### {self.rolesList[0].name}"
                    )
                else:
                    finishSetup = True
                break
            else:
                print("FLAGGED")
                break

        if finishSetup:
            msg = ""
            for role in progress["collected"]:
                concatString = f"{role} - Grants you access to Role: **{progress["collected"][role][1]}** and it's Chats\n"
                msg += concatString

            rolemsg = await progress["msg"].channel.send(
                f"{msg}",
                interactions=stoat.MessageInteractions(
                    reactions=[emoji for emoji in progress["collected"]],
                    restrict_reactions=True, # only these emoji can be added
                )
            )
            self.role_messages[rolemsg.id] = {"msg": rolemsg, "roles": progress["collected"]}
            
            await progress["msg"].delete()
            self.setup_messages.pop(event.message_id, None)

    async def _handle_role_reaction(self, event):
        # handle emoji-to-role mapping
        channelObj = self.bot.get_channel(event.channel_id)
        serverObj = self.bot.get_server(channelObj.server_id)
        memberInfo = await serverObj.fetch_member(event.user_id)
        
        p = self.role_messages.get(event.message_id)
        if not p:
            return # not one of ours

        roles = self.role_messages[str(event.message_id)]["roles"]
        roleList = memberInfo.role_ids
        for react in roles: 
            if str(event.emoji) in react:
                role = roles[react][0]
                roleList.append(str(role))
                await memberInfo.edit(roles=roleList)
                break
            elif str(event.emoji) != next(iter(react)):
                pass
            else:
                await p["msg"].channel.send("Something went wrong, please reach out to the mod team D:")
            
    @commands.command(name="react-roles", help="Create a Message for handing out Roles via reacts", usage="!volp react-roles message")
    async def reactroles(self, ctx):
        author_id = ctx.author.id
        
        for role in ctx.server.roles:
            self.rolesList.append(ctx.server.roles[f"{role}"])

        setupmsg = await ctx.send(
                f"Add a reaction to associate with the role\n### {self.rolesList[0].name}"
                )
        
        self.setup_messages[setupmsg.id] = {"msg": setupmsg, "author_id": author_id, "pending_roles" : self.rolesList, "collected": {}}

    @commands.Gear.listener()
    async def on_reaction(self, event: stoat.MessageReactEvent):
        if event.message_id in self.setup_messages:
            await self._handle_setup_reaction(event)
        elif event.message_id in self.role_messages:
            await self._handle_role_reaction(event)
        else:
            return
        
    @commands.Gear.listener()
    async def on_reaction_remove(self, event: stoat.MessageUnreactEvent):
        channelObj = self.bot.get_channel(event.channel_id)
        serverObj = self.bot.get_server(channelObj.server_id)
        memberInfo = await serverObj.fetch_member(event.user_id)
        
        p = self.role_messages.get(event.message_id)
        if not p:
            return # not one of ours

        roles = self.role_messages[str(event.message_id)]["roles"]
        roleList = memberInfo.role_ids
        for react in roles: 
            print(react)
            if str(event.emoji) in react:
                role = roles[react][0]
                print(role)
                roleList.append(str(role))
                await memberInfo.edit(roles=roleList)
                break
            elif str(event.emoji) != next(iter(react)):
                pass
            else:
                await p["msg"].channel.send("Something went wrong, please reach out to the mod team D:")

class AutoRoles(commands.Gear, name="⚜️ Auto Roles"):
    def __init__(self, bot):
        super().__init__()
        self.bot = bot
        self.autoroles = [] # List of all auto roles

    @commands.command(name="autorole", help="setup roles that should be automatically assigned on join", usage="!volp autorole-setup [add/list/remove] [role_id]")
    async def autorole(self, ctx, action, roleID: str = None):
        rolesList = []
        nameList = ""

        for role in ctx.server.roles:
            rolesList.append(ctx.server.roles[f"{role}"])

        if action == "add":
            self.autoroles.append(roleID)
            print(self.autoroles)
        elif action == "list":
            for role in rolesList:
                print(role)
                if role.id in self.autoroles:

                    nameList += "\n" + f"**{role.name}**"

            await ctx.channel.send(
                f"Current List of Auto Roles:\n{nameList}"
            )
        elif action == "remove":
            self.autoroles.pop(roleID)
        else:
            return

    @commands.Gear.listener()
    async def on_join(self, event: stoat.ServerMemberJoinEvent):
        member = event.member

        await member.edit(roles=self.autoroles)

async def setup(bot):
    await bot.add_gear(ReactRoles(bot))
    await bot.add_gear(AutoRoles(bot))
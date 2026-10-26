import discord

from discord.ext import commands
from discord.errors import Forbidden
from discord.ui import Button, View, Modal, Select
from typing import Awaitable, Callable

import shared.utilities.jsondata as data

class VcView(View):
    def __init__(self, cog, ctx, ownership, timeout = 180):
        super().__init__(timeout=timeout)
        self.cog = cog
        self.ctx = ctx
        self.ownership = ownership

    @discord.ui.select(
        placeholder="Select Command",
        options=[
            discord.SelectOption(label="Rename VC", value="1", description="Set a custom Name for your VC"),
            discord.SelectOption(label="Make Owner", value="2", description="Hand your Ownership to someone else in Call"),
            discord.SelectOption(label="User limit", value="3", description="Set a join limit"),
            discord.SelectOption(label="Lock VC", value="4", description="Lock down the Call to the rest of the server"),
            discord.SelectOption(label="Unlock VC", value="5", description="Reopen the current Call"),
            discord.SelectOption(label="Kick user", value="6", description="Kick a user from your Call")
        ],
        max_values=1
    )
    async def selectCallback(self, interaction: discord.Interaction, select):
        guild = interaction.guild
        channelID = interaction.user.voice.channel.id

        if interaction.user.voice:
            if self.ownership[channelID] == interaction.user.id:
                vc_members = interaction.user.voice.channel.members
                if select.values[0] == "1": # Rename VC
                    await interaction.response.send_modal(vcRename(self.cog, self.ctx))
                elif select.values[0] == "2": # Make Owner
                    await interaction.response.send_message(f'Who will you pass ownership to?', view=vcOwner(vc_members, self.cog, self.ctx, self.ownership))
                elif select.values[0] == "3": # User limit
                    await interaction.response.send_modal(vcLimit(self.cog, self.ctx))
                elif select.values[0] == "4": # Lock Call
                    await interaction.user.voice.channel.set_permissions(target=guild.default_role, connect=False)
                    await interaction.response.send_message(f'The Call has been successfully locked down', ephemeral=True)
                    await self.cog.cleanUp(self.ctx.message, self.cog.active_messages[self.ctx.message_id])
                elif select.values[0] == "5": # Unlock call
                    await interaction.user.voice.channel.set_permissions(target=guild.default_role, connect=True)
                    await interaction.response.send_message(f'The Call has been successfully unlocked', ephemeral=True)
                    await self.cog.cleanUp(self.ctx.message, self.cog.active_messages[self.ctx.message_id])
                elif select.values[0] == "6": # Kick user
                    await interaction.response.send_message(f'Select who you want to kick', view=vcKick(vc_members, self.cog, self.ctx), ephemeral=True)
                else:
                    pass
            else:
                await interaction.response.send_message(f'You arent the current owner of this VC. Either ask for ownership or create your own Voice chat')
        else:
            await interaction.response.send_message(f'You are not in a vocie chat. Please open one first', ephemeral=True)

    @discord.ui.button(label="❌ Cancel", style=discord.ButtonStyle.red)
    async def cancel(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_message(f'Interaction cancelled, see you next time', ephemeral=True)
        await self.cog.cleanUp(self.ctx.message, self.cog.active_messages[self.ctx.message.id])

    async def interaction_check(self, interaction: discord.Interaction):
        if interaction.user.id != self.ctx.author.id:
            await interaction.response.send_message(f'Hold up, you arent suppose to be interacting with my prompt! Get outa here >:(')
            return False
        else:
            return True

# Subclasses used for some actions
class vcRename(Modal, title='Renaming your Voice Call'):
    def __init__(self, cog, ctx):
        super().__init__()
        self.cog = cog
        self.ctx = ctx
    
    answer = discord.ui.TextInput(
        label='New Voice channel name',
        style=discord.TextStyle.paragraph,
        min_length=5,
        max_length=99,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        if interaction.user.voice:
            await interaction.user.voice.channel.edit(name=str(self.answer))
            await interaction.response.send_message(f'The voice call has been renamed to {self.answer}', ephemeral=True)
            await self.cog.cleanUp(self.ctx.message, self.cog.active_messages[self.ctx.message.id])
        else:
            await interaction.response.send_message(f'Seems like you arent in a voice call yet. Time to make one, eh?', ephemeral=True)

class vcLimit(Modal, title='Limiting amount of users in your vc'):
    def __init__(self, cog, ctx):
        super().__init__()
        self.cog = cog
        self.ctx = ctx

    answer = discord.ui.TextInput(
        label="Voice channel user limit", 
        style=discord.TextStyle.paragraph,
        placeholder="Enter a number between 0-99",
        min_length=1,
        max_length=2,
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        if interaction.user.voice:
            try:
                userLimit = int(self.answer.value)

                if not 0 <= userLimit <= 99:
                    await interaction.response.send_message(
                        "Enter a number between 0 and 99 please!",
                        ephemeral=True
                    )
                
                await interaction.user.voice.channel.edit(user_limit=userLimit)
                await interaction.response.send_message(f'The Voice Channel limit has been set to {userLimit}', ephemeral=True)
                await self.cog.cleanUp(self.ctx.message, self.cog.active_messages[self.ctx.message.id])

            except ValueError:
                await interaction.response.send_message(
                    "Not a valid number, please try again",
                    ephemeral=True
                )
        else:
            await interaction.response.send_message(f'You are not in a voice Channel, make one first!', ephemeral=True)

class vcOwner(View):
    def __init__(self, users: list[discord.User], cog, ctx, ownership, timeout = 60):
        super().__init__(timeout=timeout)
        self.selectedUser: discord.User | None = None
        self.cog = cog
        self.ctx = ctx
        self.ownership = ownership
        self.add_item(userSelect(users, self.onUserSelect))

    async def onUserSelect(self, interaction: discord.Interaction, userID):
        channelID = interaction.user.voice.channel.id
        guild = interaction.guild
        ownerNew = guild.get_member(userID)
        ownerOld = guild.get_member(self.ownership[channelID])
        
        overwrite = discord.PermissionOverwrite()
        overwrite.connect = True
        overwrite.view_channel = True

        await interaction.user.voice.channel.set_permissions(ownerNew, overwrite=overwrite)
        await interaction.user.voice.channel.set_permissions(ownerOld, overwrite=None)
        self.ownership[channelID] = ownerNew.id
        await self.cog.cleanUp(self.ctx.message, self.cog.active_messages[self.ctx.message.id])
        self.stop()
        
class vcKick(View):
    def __init__(self, users: list[discord.User], cog, ctx, timeout = 60):
        super().__init__(timeout=timeout)
        self.selectedUser: discord.User | None = None
        self.ctx = ctx
        self.cog = cog
        self.add_item(userSelect(users, self.onUserSelect))

    async def onUserSelect(self, interaction: discord.Interaction, userID):
        guild = interaction.guild
        member = guild.get_member(userID)
        await member.move_to(None)
        await interaction.response.send_message(f"User **{member}** has been kicked from your VC", ephemeral=True)
        await self.cog.cleanUp(self.ctx.message, self.cog.active_messages[self.ctx.message.id])
        self.stop()

class userSelect(Select):
    def __init__(self, users: list[discord.User], callback: Callable[[discord.Interaction, discord.User], Awaitable[None]]):
        options = [
            discord.SelectOption(label=user.display_name, value=str(user.id))
            for user in users
        ]
        super().__init__(
            placeholder="Pick a user....", 
            min_values=1, 
            max_values=1, 
            options=options
        )
        self._done_callback = callback

    async def callback(self, interaction: discord.Interaction):
        selectedID = int(self.values[0])
        await self._done_callback(interaction, selectedID)

class Voice(commands.Cog, name="🔊 Voice Channel"):
    def __init__(self, bot):
        self.bot = bot
        self.color = discord.Color.blue()

        self.channelList = []
        self.categoryList = []
        self.active_messages = {}
        self.ownership = {}

        try:
            self.data = data._load_json("voice_channels.json")
            self.channelList = self.data["Discord"]["ChannelList"]
            self.ownership = self.data["Discord"]["Ownership"]
        except Exception as e:
            pass

    async def cleanUp(self, ctx, interaction):
        try:
            await ctx.delete()
            await interaction.delete()
        except discord.HTTPException:
            pass

        if ctx.id in self.active_messages:
            del self.active_messages[ctx.id]

    @commands.Cog.listener()
    async def on_voice_state_update(self, member: discord.Member, before: discord.VoiceState, after: discord.VoiceState):
        channelName = f"{member.display_name}'s Room"

        loadedData = self.data.get("Discord")
        
        overwrite = discord.PermissionOverwrite()
        overwrite.connect = True
        overwrite.view_channel = True

        if after.channel:
            if after.channel.name == "Create Voice Channel":
                tempChannel = await after.channel.clone(name=channelName)
                await member.move_to(tempChannel)
                await after.channel.set_permissions(member, overwrite=overwrite)
                self.channelList.append(tempChannel.id)
                self.ownership[tempChannel.id] = member.id

                loadedData["Ownership"] = self.ownership
                loadedData["ChannelList"] = self.channelList

                data._dump_json("voice_channels.json", self.data)

        if before.channel:
            if before.channel.id in self.channelList:
                if len(before.channel.members) == 0:
                    self.channelList.remove(before.channel.id)
                    self.ownership.pop(str(before.channel.id))
                    await before.channel.delete()
                    
                    loadedData["Ownership"] = self.ownership
                    loadedData["ChannelList"] = self.channelList
    
                    data._dump_json("voice_channels.json", self.data)

    @commands.command(name='vc', help="starts a discord interaction for vc commands", usage="/f vc")
    async def vc(self, ctx):
        embed = discord.Embed(
            title= f"{ctx.author.display_name}'s\n🔊 | Voice Channel Commands",
            description= f"Use the dropdown menu to select the command you want to use.",
            color= self.color
        )

        view = VcView(self, ctx, self.ownership)
        response = await ctx.send(embed=embed, view=view)
        self.active_messages[ctx.message.id] = response

async def setup(bot):
    await bot.add_cog(Voice(bot))
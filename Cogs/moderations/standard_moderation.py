from datetime import datetime, timedelta, timezone
from typing import Optional
import time

import discord
from discord.ext import commands, tasks
from discord.ext.commands import has_permissions, CheckFailure, CommandError

import shared.utilities.jsondata as jd

class Standard_Mod(commands.Cog, name="⚔️ Moderation - Standard"):
    def __init__(self, bot):
        super().__init__()

        self.bot = bot
        self.serverId = None
        self.permission_denied_message = "Looks like you dont have the required permissions to moderate"

        try:
            self.data = jd._load_json("timers.json")
            self.bad_people = self.data["Discord"]
        except Exception as e:
            print(e)
    
    """ Commands for standard moderation """
    ##### -------------------------- #####
    #### Member management
    @commands.command(name="timeout", help="Timeout a Member in the server", usage="!volp timeout [Member] [seconds] [minutes] [hours] [days] [weeks] (reason)")
    @has_permissions(moderate_members=True)
    async def _timeout(self, ctx, member: discord.Member, seconds: int = 0, minutes: int = 0, hours: int = 0, days: int = 0, weeks: int = 0, reason: str = None):
        duration = timedelta(seconds=seconds, minutes=minutes, hours=hours, days=days, weeks=weeks)
        timestamp = (datetime.now(timezone.utc) + duration).timestamp()
        await member.timeout(duration, reason=reason)
        await ctx.reply(f"{member.mention} has been muted until <t:{int(timestamp)}:f>.")

    @commands.command(name="kick", help="Kick a Member from the server", usage="!volp kick [Member] (reason)")
    @has_permissions(kick_members=True)
    async def _kick(self, ctx, member: discord.Member, reason: str = None):
        await member.kick(reason)
        await ctx.reply(f"{member.mention} has been kicked from {ctx.guild.name}.")

    @commands.command(name="ban", help="Ban a Member from the server", usage="!volp ban [Member] (reason)")
    @has_permissions(ban_members=True)
    async def _ban(self, ctx, member: discord.Member, reason: str = None):
        await member.ban(reason)
        await ctx.reply(f"{member.mention} has been banned from {ctx.guild.name}.")

    @commands.command(name="mute", help="Server Mute (VC) a member in this Server", usage="!volp mute [member] (duration mm/hh/dd/ww)")
    @has_permissions(manage_guild=True)
    async def _mute(self, ctx, member: discord.Member, minutes: int = 0, hours: int = 0, days: int = 0, weeks: int = 0, reason: str = None):
        duration = timedelta(seconds=0, minutes=minutes, hours=hours, days=days, weeks=weeks)
        timestamp = (datetime.now(timezone.utc) + duration).timestamp()

        if str(duration) != "0:00:00":
            bad_people = self.data.get("Discord")
            self.bad_people["Muted"][member.id] = timestamp

            self.serverId = ctx.guild.id

            if not self._unmute_task.is_running():
                self._unmute_task.start()
                pass

            bad_people = self.bad_people
            jd._dump_json("timers.json", self.data)

        await member.edit(mute=True)
        await ctx.reply(f"{member.mention} has been muted!")

    @commands.command(name="unmute", help="Server Unmute (VC) a member in this Server", usage="!volp unmute [member]")
    @has_permissions(manage_guild=True)
    async def _unmute(self, ctx, member: discord.Member):
        await member.edit(mute=False)
        await ctx.reply(f"{member.mention} has been unmuted!")

    @commands.command(name="deafen", help="Server Deafen (VC) a member in this Server", usage="!volp deafen [member] (duration mm/hh/dd/ww)")
    @has_permissions(manage_guild=True)
    async def _deafen(self, ctx, member: discord.Member, minutes: int = 0, hours: int = 0, days: int = 0, weeks: int = 0, reason: str = None):
        duration = timedelta(seconds=0, minutes=minutes, hours=hours, days=days, weeks=weeks)
        timestamp = (datetime.now(timezone.utc) + duration).timestamp()

        if str(duration) != "0:00:00":
            bad_people = self.data.get("Discord")
            self.bad_people["Muted"][member.id] = timestamp

            
            self.serverId = ctx.guild.id
            if not self._undeafen_task.is_running():
                self._undeafen_task.start()

            bad_people = self.bad_people
            jd._dump_json("timers.json", self.data)

        await member.edit(deafen=True)
        await ctx.reply(f"{member.mention} has been deafend!")

    @commands.command(name="undeafen", help="Server Undeafen (VC) a member in this Server", usage="!volp undeafen [member]")
    @has_permissions(manage_guild=True)
    async def _undeafen(self, ctx, member: discord.Member):
        await member.edit(deafen=False)
        await ctx.reply(f"{member.mention} has been undeafend!")

    ##### -------------------------- #####
    ### Channel management
    @commands.command(name="slowmode", help="Enable/Disable Slowmode in channels", usage="!volp slowmode [enable/disable] [amount (only on enable, default is 30sec)]")
    @has_permissions(manage_channels=True)
    async def _slowmode(self, ctx, option, duration: Optional[int] = 30):
        valid_options = ["enable", "disable"]

        if option in valid_options:
            delay = duration if option == "enable" else 0
            await ctx.channel.edit(slowmode_delay=delay)
            if option == "enable":
                await ctx.reply(f"Slow mode enabled for Channel **{ctx.channel.name}** (Duration: {delay})")
            else:
                await ctx.reply(f"Slow mode disabled for Channel **{ctx.channel.name}**")
        else:
            raise CommandError
    
    @commands.command(name="lockdown", help="Lock down the Channel you are currently in", usage="!volp lockdown")
    @has_permissions(manage_channels=True)
    async def _lockdown(self, ctx):
        overwrite = discord.PermissionOverwrite()
        overwrite.send_messages = False

        everyoneRole = ctx.guild.default_role

        await ctx.channel.set_permissions(everyoneRole, overwrite=overwrite)
        await ctx.reply("Channel is now in lockdown!")

    @commands.command(name="unlock", help="Lock down the Channel you are currently in", usage="!volp unlock")
    @has_permissions(manage_channels=True)
    async def _unlock(self, ctx):
        overwrite = discord.PermissionOverwrite()
        overwrite.send_messages = True

        everyoneRole = ctx.guild.default_role

        await ctx.channel.set_permissions(everyoneRole, overwrite=overwrite)
        await ctx.reply("Channel is now in unlocked!")

    @commands.command(name="purge", help="Deletes a set amount of messages (optionally from a vertain User)", usage="!volp purge [amount] (member)")
    @has_permissions(manage_messages=True)
    async def _purge(self, ctx, amount: int = 0, member: Optional[discord.Member] = None):
        max_amount = 50

        if amount >= max_amount:
            ctx.reply("Woah there buddy! Thats is WAYYY to many messages! (Max is 50)")
        elif amount == 0:
            ctx.reply("No amount was given. No messages will be removed")
        else:
            if member:
                check_func = lambda msg: msg.author == member and not msg.pinned
                await ctx.message.delete()
                deleted = await ctx.channel.purge(limit=amount, check=check_func)
                await ctx.channel.send(f"Purged {len(deleted)} messages from User: {member.mention}")
            else:
                check_func = lambda msg: not msg.pinned
                await ctx.message.delete()
                deleted = await ctx.channel.purge(limit=amount, check=check_func)
                await ctx.channel.send(f"Purged {len(deleted)} messages")

    """ Loops """
    @tasks.loop(seconds=60)
    async def _unmute_task(self):
        print("Checking times")
        timestamp_now = (datetime.now(timezone.utc)).timestamp()
        bad_persons = self.data.get("Discord")
        remove_list = []
        for user, stamp in bad_persons["Muted"].items():
            if timestamp_now >= stamp:
                remove_list.append(user)
                guild = await self.bot.fetch_guild(self.serverId)
                member = await guild.fetch_member(user)
                await member.edit(mute=False)

                dm = await member.create_dm()
                await dm.send(f"{guild.name}\nYou have been unmuted and can paritipate in voice channels again")

        for person in remove_list:
            self.bad_people["Muted"].pop(person)
            bad_persons = self.bad_people
            jd._dump_json("timers.json", self.data)

        if not bad_persons["Muted"]:
            self._unmute_task.stop()

    @tasks.loop(seconds=60)
    async def _undeafen_task(self):
        print("Checking times")
        timestamp_now = (datetime.now(timezone.utc)).timestamp()
        bad_persons = self.data.get("Discord")
        remove_list = []
        for user, stamp in bad_persons["Deafen"].items():
            if timestamp_now >= stamp:
                remove_list.append(user)
                guild = await self.bot.fetch_guild(self.serverId)
                member = await guild.fetch_member(user)
                await member.edit(deafen=False)

                dm = await member.create_dm()
                await dm.send(f"{guild.name}\nYou have been undeafen and can paritipate in voice channels again")

        for person in remove_list:
            self.bad_people["Deafen"].pop(person)
            bad_persons = self.bad_people
            jd._dump_json("timers.json", self.data)

        if not bad_persons["Muted"]:
            self._unmute_task.stop()

    """ Error handling (mainly reply when someone doesnt have permissions) """
    ##### -------------------------- #####
    ### Member Management
    @_timeout.error
    async def _timeout_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_kick.error
    async def _kick_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_ban.error
    async def _ban_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_mute.error
    async def _mute_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_unmute.error
    async def _unmute_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_deafen.error
    async def _deafen_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_undeafen.error
    async def _undeafen_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    ##### -------------------------- #####
    ### Channel management
    @_slowmode.error
    async def _slowmode_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        elif CommandError:
            await ctx.reply(f"Something went wrong when trying to use '!volp slowmode'\n{error}")
        else:
            print(f"ERROR 403: {error}")

    @_lockdown.error
    async def _lockdown_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_unlock.error
    async def _unlock_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

    @_purge.error
    async def _purge_error(self, ctx, error):
        if isinstance(error, CheckFailure):
            await ctx.reply(self.permission_denied_message)
        else:
            print(f"ERROR 403: {error}")

async def setup(bot):
    await bot.add_cog(Standard_Mod(bot)) 
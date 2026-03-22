import discord
from discord.ext import commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# ================== ตั้งค่า ID ห้อง ==================
VOICE_LOG_ID = 1485363153704456426
MESSAGE_LOG_ID = 1485363675815608550
BAN_LOG_ID = 1485363333631705098
KICK_LOG_ID = 1485364045040062556
CHANNEL_LOG_ID = 1485364118025404446
ROLE_LOG_ID = 1485364206319702096
DELETE_CHANNEL_LOG_ID = 1485364338125574235
MEDIA_LOG_ID = 1485364461941424168

# ===================================================

def get_channel(guild, channel_id):
    return guild.get_channel(channel_id)

@bot.event
async def on_ready():
    print(f"บอทออนไลน์: {bot.user}")

# ================== เข้า/ออกห้องเสียง ==================
@bot.event
async def on_voice_state_update(member, before, after):
    channel = get_channel(member.guild, VOICE_LOG_ID)

    if before.channel != after.channel:
        if after.channel:
            await channel.send(f"🔊 ผู้ใช้ {member} เชื่อมต่อห้อง {after.channel}")
        elif before.channel:
            await channel.send(f"❌ ผู้ใช้ {member} ออกจากห้อง {before.channel}")

# ================== ลบข้อความ ==================
@bot.event
async def on_message_delete(message):
    if message.author.bot:
        return

    channel = get_channel(message.guild, MESSAGE_LOG_ID)

    msg = f"🗑️ ผู้ใช้ {message.author} ลบข้อความใน {message.channel}\n"
    msg += f"ข้อความ: {message.content}"

    await channel.send(msg)

# ================== แบน ==================
@bot.event
async def on_member_ban(guild, user):
    log_channel = get_channel(guild, BAN_LOG_ID)

    async for entry in guild.audit_logs(limit=1, action=discord.AuditLogAction.ban):
        moderator = entry.user
        await log_channel.send(
            f"🔨 ผู้ใช้ {user} ถูกแบน โดย {moderator}"
        )

# ================== เตะ ==================
@bot.event
async def on_member_remove(member):
    log_channel = get_channel(member.guild, KICK_LOG_ID)

    async for entry in member.guild.audit_logs(limit=1, action=discord.AuditLogAction.kick):
        if entry.target.id == member.id:
            moderator = entry.user
            await log_channel.send(
                f"👢 ผู้ใช้ {member} ถูกเตะ โดย {moderator}"
            )
            return

# ================== แก้ไขห้อง ==================
@bot.event
async def on_guild_channel_update(before, after):
    log_channel = get_channel(after.guild, CHANNEL_LOG_ID)

    async for entry in after.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_update):
        moderator = entry.user
        await log_channel.send(
            f"⚙️ ห้อง {before.name} ถูกแก้ไขเป็น {after.name} โดย {moderator}"
        )
        break

# ================== ลบช่อง ==================
@bot.event
async def on_guild_channel_delete(channel_deleted):
    log_channel = get_channel(channel_deleted.guild, DELETE_CHANNEL_LOG_ID)

    async for entry in channel_deleted.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete):
        moderator = entry.user
        await log_channel.send(
            f"🗑️ ห้อง {channel_deleted.name} ถูกลบ โดย {moderator}"
        )
        break

# ================== ให้ยศ / แก้ role ==================
@bot.event
async def on_member_update(before, after):
    log_channel = get_channel(after.guild, ROLE_LOG_ID)

    before_roles = set(before.roles)
    after_roles = set(after.roles)

    added_roles = after_roles - before_roles
    removed_roles = before_roles - after_roles

    if added_roles:
        for role in added_roles:
            async for entry in after.guild.audit_logs(limit=1, action=discord.AuditLogAction.member_role_update):
                moderator = entry.user
                await log_channel.send(
                    f"🎖️ ผู้ใช้ {moderator} ได้ให้ยศ {role.name} กับ {after}"
                )
                break

    if removed_roles:
        for role in removed_roles:
            async for entry in after.guild.audit_logs(limit=1, action=discord.AuditLogAction.member_role_update):
                moderator = entry.user
                await log_channel.send(
                    f"❌ ผู้ใช้ {moderator} ได้ถอดยศ {role.name} ออกจาก {after}"
                )
                break

# ================== ไฟล์ / รูป ==================
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.attachments:
        log_channel = get_channel(message.guild, MEDIA_LOG_ID)

        files = "\n".join([att.url for att in message.attachments])

        await log_channel.send(
            f"📁 ผู้ใช้ {message.author} ส่งไฟล์ใน {message.channel}\n{files}"
        )

    await bot.process_commands(message)

import os
bot.run(os.getenv("TOKEN"))
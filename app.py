import discord
from discord.ext import commands
import json
import os

# Configuration
SERVER_NAME = "Your server name"
ADMIN_ROLE_ID = 123456789
SUPPORT_COMMAND_ENABLED = True
TICKET_CHANNEL_ID = 123456789
VERIFIED_ROLE_ID = 123456789

# File to store panel message ID for persistence
CONFIG_FILE = "config.json"

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix='?', intents=intents)

# Load configuration
def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {"verify_panel_message_id": None}

# Save configuration
def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f)

config = load_config()

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')

@bot.command()
@commands.has_role(ADMIN_ROLE_ID)
async def verifypanel(ctx):
    """Send the verification panel (Admin only)"""
    embed = discord.Embed(
        title=f"Welcome to {SERVER_NAME}!",
        description="Please press the button below to verify yourself." + 
                   (" If something doesn't work, please run the command ?support, and I will give you access to a ticket channel." 
                    if SUPPORT_COMMAND_ENABLED else ""),
        color=discord.Color.blue()
    )
    embed.set_footer(text="Bot made with ❤️ by Vipaaxx") # MIT license, not allowed to remove this!
    
    view = discord.ui.View()
    verify_button = discord.ui.Button(style=discord.ButtonStyle.primary, label="Verify", custom_id="verify_button")
    view.add_item(verify_button)
    
    message = await ctx.send(embed=embed, view=view)
    
    # Save the message ID for persistence
    config["verify_panel_message_id"] = message.id
    config["verify_panel_channel_id"] = ctx.channel.id
    save_config(config)

@bot.command()
@commands.has_role(ADMIN_ROLE_ID)
async def unverify(ctx, member: discord.Member):
    """Unverify a member (Admin only)"""
    verified_role = ctx.guild.get_role(VERIFIED_ROLE_ID)
    if verified_role in member.roles:
        await member.remove_roles(verified_role)
        await ctx.send(f"{member.mention} has been unverified.")
    else:
        await ctx.send(f"{member.mention} is not verified.")

@bot.command()
async def support(ctx):
    """Gives access to the ticket channel"""
    if not SUPPORT_COMMAND_ENABLED:
        await ctx.send("The support command is currently disabled.")
        return
        
    ticket_channel = ctx.guild.get_channel(TICKET_CHANNEL_ID)
    if ticket_channel:
        await ticket_channel.set_permissions(ctx.author, view_channel=True, send_messages=True)
        await ctx.send(f"You've been granted access to {ticket_channel.mention}.")
    else:
        await ctx.send("Support channel not found. Please contact an administrator.")

@bot.command()
async def author(ctx):
  await ctx.send("The origional developer of this bot is `vipaaxx`, check out his website: https://vipaaxx.tech") # MIT license, not allowed to remove this!

@bot.event
async def on_interaction(interaction):
    """Handle button interactions"""
    if interaction.type == discord.InteractionType.component:
        if interaction.data["custom_id"] == "verify_button":
            # Verify the user
            verified_role = interaction.guild.get_role(VERIFIED_ROLE_ID)
            if verified_role and verified_role not in interaction.user.roles:
                await interaction.user.add_roles(verified_role)
                await interaction.response.send_message("You have been verified!", ephemeral=True)
            elif verified_role in interaction.user.roles:
                await interaction.response.send_message("You are already verified!", ephemeral=True)
            else:
                await interaction.response.send_message("Error: Verified role not found. Please contact an administrator.", ephemeral=True)

# Handle button clicks even after restart
@bot.event
async def on_ready():
    # Recreate the view for the verify panel if it exists
    if config.get("verify_panel_message_id") and config.get("verify_panel_channel_id"):
        channel = bot.get_channel(config["verify_panel_channel_id"])
        if channel:
            try:
                message = await channel.fetch_message(config["verify_panel_message_id"])
                view = discord.ui.View()
                verify_button = discord.ui.Button(style=discord.ButtonStyle.primary, label="Verify", custom_id="verify_button")
                view.add_item(verify_button)
                await message.edit(view=view)
            except:
                pass  # Message might have been deleted

# Run the bot with your token
bot.run("YOUR_BOT_TOKEN_HERE")
# If you dont want your bot token here, do this:
# go all the way up and add this code:
# import dotenv
# above 'SERVER_NAME = "Your server name"' add this:
# load_dotenv()
# under 'VERIFIED_ROLE_ID = 123456789' add:
# TOKEN = os.getenv("DISCORD_TOKEN")
# and replace "bot.run("YOUR_BOT_TOKEN_HERE")" with this:
# bot.run(TOKEN)

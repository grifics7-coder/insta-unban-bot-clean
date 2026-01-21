import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# OpenAI client
client_openai = OpenAI(api_key=OPENAI_API_KEY)

# Discord bot setup
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# Bot ready event
@bot.event
async def on_ready():
    await bot.tree.sync()  # sync slash commands
    print(f"Logged in as {bot.user}")
    print("Slash commands synced")

# Function to generate Instagram unban text
def generate_unban_text(username: str, reason: str, email: str):
    prompt = f"""
Write a polite and professional Instagram account appeal.

Username: {username}
Email: {email}
Reason: {reason}

Make the message respectful and compliant with Instagram Community Guidelines.
"""
    response = client_openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You generate Instagram appeal messages."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=200
    )
    return response.choices[0].message.content

# Admin-only /unban slash command
@bot.tree.command(name="unban", description="Generate Instagram unban appeal")
@app_commands.describe(
    username="Instagram username",
    email="Your email address",
    reason="Reason for ban / appeal"
)
@app_commands.checks.has_permissions(administrator=True)
async def unban(interaction: discord.Interaction, username: str, email: str, reason: str):
    await interaction.response.defer(thinking=True)
    try:
        text = generate_unban_text(username, reason, email)
        if len(text) > 1900:
            text = text[:1900] + "..."
        await interaction.followup.send(f"📩 **Instagram Unban Appeal**\n\n{text}")
    except Exception as e:
        await interaction.followup.send(f"❌ Error generating appeal:\n```{e}```", ephemeral=True)

# Handle non-admin errors
@unban.error
async def unban_error(interaction: discord.Interaction, error):
    if isinstance(error, app_commands.errors.MissingPermissions):
        await interaction.response.send_message(
            "❌ You must be an **Administrator** to use this command.",
            ephemeral=True
        )

# Run bot
bot.run(DISCORD_TOKEN)

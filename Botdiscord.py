import datetime
import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv

from Code import _35MonsUU as MUU
from Code import lockout as lcko
from Dictionnaries import Greet_Quotes as GQ


# === CONFIGURATION ===

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.presences = True

# Just made this to get rid of the stupid fake error on bot.user.name
class MyBot(commands.Bot):
    user: discord.ClientUser  # type: ignore

bot = MyBot(command_prefix="!", intents=intents)


# === SYNCHRONISATION ===

@bot.event
async def on_ready():
    print(f"[{bot.user.name}'s Breads of Ruin]")
    try:
        # This sends your @bot.tree.commands to Discord's servers
        synced = await bot.tree.sync() 
        print(f"{len(synced)} PP of Overheat")
    except Exception as e:
        print(f"Error syncing: {e}")

async def is_owner(interaction: discord.Interaction) -> bool:
    return await bot.is_owner(interaction.user)


# === === === === COMMANDS === === === ===


@bot.tree.command(name="hello", description="Say hello")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.allowed_installs(guilds=True, users=True)
async def hello_slash(interaction: discord.Interaction):
    intro=f"""
    `[The opposing {bot.user.name}'s Breads of Ruin]`
-# The opposing {bot.user.name}'s Beads of Ruin weakened the reading ability of all surrounding 35ers!
    """
    await interaction.response.send_message(f"{intro}\nHello I'm {bot.user.name}")


# ==== 35 lockout ==== needs some rework

'''
# Command to launch a 35 Lockout waiting room with optional custom Pokemon list
@bot.tree.command(name="lockout", description="Launch a 35 Lockout waiting room")
@app_commands.describe(pokemon_list="Optional list of 35 Pokemon")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.allowed_installs(guilds=True, users=True)
async def lockout(interaction: discord.Interaction, pokemon_list: str = None):
    parsed_list = None

    # Verification and parsing of the custom Pokemon list
    if pokemon_list:
        # Replace commas and newlines with spaces to unify separators
        clean_text = pokemon_list.replace(",", " ").replace("\n", " ")
        # Split by spaces and remove empty entries
        parsed_list = [pkmn.strip() for pkmn in clean_text.split(" ") if pkmn.strip()]

        # Validation check: must have at least 35 Pokemon
        if len(parsed_list) != 35:
            await interaction.response.send_message(
                f"⚠️ The list must contain 35 Pokemons (you provided {len(parsed_list)}).", 
                ephemeral=True
            )
            return

    # Create waiting room embed and view with validated list
    embed, view = lcko.create_embed_and_view(parsed_list)
    await interaction.response.send_message(embed=embed, view=view)

'''

# ==== 35Mons UU ====

@bot.tree.command(name="week_usage", description="Fetch all replay of the week to get usages")
@app_commands.describe(year="Default : Actual year", month="Default : Actual Month", week="Default : precedent week")
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.check(is_owner)
async def Getreplay(interaction: discord.Interaction, week: int | None = None, month: int | None = None, year: int | None = None):
    
    # Automatic fill of optional argument of the commands
    today = datetime.date.today()
    if week is None:
        week = MUU.week_of_month(today) - 1  # fetch last week replays for most usage
    if month is None:
        month = today.month
    if year is None:
        year = today.year

    await interaction.response.defer() # avoid bot timeout
    replay_list = await MUU.Get_Replay_week(interaction.channel, week, month, year)
    usage_dict = MUU.Replay_Usage_Extract(replay_list)
    MUU.Dict_To_csv_Week(usage_dict,year,month,week)
    await interaction.followup.send(f"OHKO-ed {len(replay_list)} replays")



# === LAUNCH ===

load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')
if TOKEN is None:
    raise RuntimeError("DISCORD_TOKEN is not set in .env")
bot.run(TOKEN)
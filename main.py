import asyncio
import discord
from discord.ext import commands
from yt_dlp import YoutubeDL

setup_done = False
game_started = False
day = False
night = False

voice_client: discord.voice_client
voice_channel: discord.channel.VoiceChannel



ydl_opts = {
    'format': 'bestaudio',
    'noplaylist': True
}

#initialzes constants for getting the music
with YoutubeDL(ydl_opts) as ydl:
    INFO_MUSIC_DAY = ydl.extract_info("https://youtu.be/bXT96SVp0jg?si=-SOWTfkXMjnrsSAD&t=57", download=False)
    URL_MUSIC_DAY = INFO_MUSIC_DAY['url']
    INFO_MUSIC_NIGHT = ydl.extract_info("https://youtu.be/CDWtH8eHeEU?si=8wGJTL4TZuh1G9CZ&t=59", download=False)
    URL_MUSIC_NIGHT = INFO_MUSIC_NIGHT['url']

def create_day_music():
    return discord.FFmpegOpusAudio(URL_MUSIC_DAY, executable="C:\\Users\\idlog\\Desktop\\Discord Bots\\BloodOnTheClockTower-Bot\\ffmpeg\\bin\\ffmpeg.exe")

def create_night_music():
    return discord.FFmpegOpusAudio(URL_MUSIC_NIGHT, executable="C:\\Users\\idlog\\Desktop\\Discord Bots\\BloodOnTheClockTower-Bot\\ffmpeg\\bin\\ffmpeg.exe")

#define guild
GUILD_ID = discord.Object(id=1232751179600236626)


class Client(commands.Bot):
    async def on_ready(self):
        print(f'Logged on as {self.user}!')


        #syncs bot with discord server
        try:
            guild = discord.Object(id=1232751179600236626)
            synced = await self.tree.sync(guild=guild)
            print(f'Sync {len(synced)} commands to guild {guild.id}')

        except Exception as e:
            print(f'Error syncing commands: {e}')    

    #answers on messages
    async def on_message(self, message):
        if message.author == self.user:
            return
        
        if message.content.startswith('Hello there'):
            await message.channel.send(f'Oh, General {message.author}')


#rights
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
client = Client(command_prefix="!", intents=intents)


#looby invite link
@client.tree.command(name="send_lobby_invite",description="Enter lobby link to share with everyone", guild=GUILD_ID)
async def lobby(interaction: discord.Interaction, lobbylink: str):
    embed = discord.Embed(title="Blood on the Clocktower Town Square", url=lobbylink, description="A free, virtual Blood on the Clocktower Town Square and Grimoire to help you run (online) games both as a storyteller and player.", color=discord.Color.red())
    embed.set_thumbnail(url="https://clocktower.online/static/apple-icon.png")
    await interaction.response.send_message(embed=embed)


#channel parameters
day: discord.channel.TextChannel
helpcenter: discord.channel.TextChannel
village_square: discord.channel.VoiceChannel; village_square = None
church: discord.channel.VoiceChannel
tavern: discord.channel.VoiceChannel
forge: discord.channel.VoiceChannel
hostel: discord.channel.VoiceChannel

waiting_room: discord.channel.VoiceChannel


#setup command
@client.tree.command(name="setup_automatic",description="Creates automatically text and voice channels for the game.", guild=GUILD_ID)
async def setup_automatic(interaction: discord.Interaction):
    await interaction.response.defer()

    #prepares channels for the game
    town = await interaction.guild.create_category(name="town")
    global day; day = await interaction.guild.create_text_channel(name="day", category=town)
    global helpcenter; helpcenter = await interaction.guild.create_text_channel(name="helpcenter", category=town)
    global village_square; village_square = await interaction.guild.create_voice_channel(name="Village Square", category=town)
    global church; church = await interaction.guild.create_voice_channel(name="Church", category=town)
    global tavern; tavern = await interaction.guild.create_voice_channel(name="Tavern", category=town)
    global forge; forge = await interaction.guild.create_voice_channel(name="Forge", category=town)
    global hostel; hostel = await interaction.guild.create_voice_channel(name="Hostel", category=town)
   
    #prepares channels for users who wait for the next round or are afk
    waiting_room_category = await interaction.guild.create_category(name="Waiting Room")
    global waiting_room; waiting_room = await interaction.guild.create_voice_channel(name="Waiting Room", category=waiting_room_category)

    #global setup_done; setup_done = True
    await interaction.followup.send("Setup completed.")


# @client.tree.command(name="setup_manual",description="Creates automatically text and voice channels for the game.", guild=GUILD_ID)
# async def setup_manuel(interaction: discord.Interaction, main_text_channel_id: str, hub_voice_channel_id: str, first_voice_channel_id: str, second_voice_channel_id: str, third_voice_channel: str, fourth_voice_channel: str):

    # #sets already existing channels as the channels for the game
    # global day; day = interaction.guild.get_channel(main_text_channel_id)

    # await print(day)

    # global setup_done; setup_done = True
    # await interaction.response.send_message("Setup completed.")



#game commands
@client.tree.command(name="start_game", description="Starts the game.", guild=GUILD_ID)
async def start_game(interaction: discord.Interaction):
    await interaction.response.defer()

    global game_started; game_started = True
    global day; day = False
    global night; night = False
    
    error = False

    #connecting bot to voice channel
    global voice_client; voice_client = interaction.guild.voice_client
    global voice_channel; 

    if voice_client is None:
        if not village_square is None:
            voice_channel = village_square
            voice_client = await voice_channel.connect()
        elif interaction.user.voice is None:
            await interaction.followup.send("Game could not start. You must be connected to a channel!")
            error = True
        else:
            voice_channel = interaction.user.voice.channel
            voice_client = await voice_channel.connect()

    if error == False:
        await interaction.followup.send("The game started!")


@client.tree.command(name="start_day", description="Starts the day and pulls everyone back to the main channel after 5 minutes.", guild=GUILD_ID)
async def start_day(interaction: discord.Interaction):
    await interaction.response.defer()

    global day; day = True
    embed_day_start = discord.Embed(title="Day Started", description="@everyone The day has begun.")
    embed_day_start = discord.Embed(title="End of the Day", description="@everyone The day is over time to vote.")

    await interaction.followup.send(embed=embed_day_start)

    #plays some day music
    if voice_client.is_playing():
        voice_client.stop()
    voice_client.play(create_day_music())
    
    await asyncio.sleep(300)
    await interaction.followup.send(embed=embed_day_start)


@client.tree.command(name="start_night", description="Starts the night.", guild=GUILD_ID)
async def start_night(interaction: discord.Interaction):
    await interaction.response.defer()

    global night; night = True

    embed_night_start = discord.Embed(title="Night Started", description="@everyone The moons shines bright.")
    await interaction.channel.send(embed=embed_night_start)

    #plays some night music
    if voice_client.is_playing():
        voice_client.stop()
    
    voice_client.play(create_night_music())
    


@client.tree.command(name="end_game", description="Ends the game.", guild=GUILD_ID)
async def end_game(interaction: discord.Interaction):
    await interaction.response.defer()

    global game_started; 
    if game_started == True:
        global day; day = False
        global night; night = False

        if voice_client.is_playing():
            voice_client.stop()
        
        await voice_client.disconnect()
        
        game_started = False
        await interaction.followup.send("The game ended.")
    else:
        await interaction.followup.send("There is no game running rightnow.")



#connection to real bot
client.run('')
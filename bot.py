import discord
from discord.ext import commands, tasks
import datetime
import os
import requests
from bs4 import BeautifulSoup
import asyncio
import json
from dotenv import load_dotenv

# ==============================
# LOAD TOKEN
# ==============================
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# ==============================
# CONFIG
# ==============================
NEWS_ID = 1492296471180087306
BIRTHDAY_CHANNEL_ID = 1492309326034108498
MATCH_CHANNEL_ID = 1492981805207392316
LEADERBOARD_CHANNEL_ID = 1492984922619515110

DATA_FILE = "points.json"
MATCH_HISTORY_FILE = "matches.json"

ROLE_IDS = [
    1492990987855990904,  # 1st place
    1492991735809179738,  # 2nd place
    1492992196931227749   # 3rd place
]

MONTH_ROLES = {
    1: 1485786003602935960,
    2: 1485786431073947791,
    3: 1485786736817733897,
    4: 1485787401275052032,
    5: 1485789083908182247,
    6: 1485793506743288083,
    7: 1485794668502319245,
    8: 1485795371878846494,
    9: 1485796283816873994,
    10: 1485796922160840714,
    11: 1485797324562104471,
    12: 1485797526442479697
}

bad_words = [
    "faggot", "nigger", "nigga", "whore", "slut",
    "chink", "nibba", "shemale", "transgenderism",
    "illegal", "illegal_immigration",
    "illegal_immigrant", "immigration",
    "alien", "wetback"
]

# ==============================
# BOT SETUP
# ==============================
intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ==============================
# FILE SYSTEM
# ==============================
def load_points():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_points(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def load_matches():
    if not os.path.exists(MATCH_HISTORY_FILE):
        return {}
    with open(MATCH_HISTORY_FILE, "r") as f:
        return json.load(f)

def save_matches(data):
    with open(MATCH_HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=4)

# ==============================
# NEWS SYSTEM
# ==============================
def get_news():
    url = "https://www.wst.tv/news/"
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    news_list = []
    articles = soup.find_all("a")

    for article in articles:
        title = article.get_text().strip()
        link = article.get("href")

        if title and link and "/news/" in link:
            if not link.startswith("http"):
                link = "https://www.wst.tv" + link

            news_list.append((title, link))

        if len(news_list) == 5:
            break

    return news_list

@bot.command()
async def news(ctx):
    news_list = get_news()

    if not news_list:
        return await ctx.send("No news found ❌")

    msg = ""
    for title, link in news_list:
        msg += f"📰 {title}\n{link}\n\n"

    await ctx.send(msg)

last_sent_titles = set()

@tasks.loop(hours=2)
async def auto_news():
    channel = bot.get_channel(NEWS_ID)
    if not channel:
        return

    news_list = get_news()
    new_news = []

    for title, link in news_list:
        if title not in last_sent_titles:
            new_news.append((title, link))
            last_sent_titles.add(title)

    if not new_news:
        return

    msg = ""
    for title, link in new_news:
        msg += f"📰 {title}\n{link}\n\n"

    await channel.send(msg)

@auto_news.before_loop
async def before_auto_news():
    await bot.wait_until_ready()
    await asyncio.sleep(7200)

# ==============================
# BIRTHDAY SYSTEM
# ==============================
def is_first_day():
    return datetime.date.today().day == 1

last_sent_date = None

@tasks.loop(hours=1)
async def send_birthday():
    global last_sent_date

    today = datetime.date.today()

    if not is_first_day():
        return

    if last_sent_date == today:
        return

    role_id = MONTH_ROLES.get(today.month)
    if not role_id:
        return

    channel = bot.get_channel(BIRTHDAY_CHANNEL_ID)
    if not channel:
        return

    await channel.send(
        f"🎉 Happy Birthday to our {today.strftime('%B')} legends! <@&{role_id}> 🎂"
    )

    last_sent_date = today

# ==============================
# RANK SYSTEM
# ==============================
async def update_roles(guild):
    points = load_points()
    sorted_users = sorted(points.items(), key=lambda x: x[1], reverse=True)

    roles = [guild.get_role(role_id) for role_id in ROLE_IDS]

    for role in roles:
        if role:
            for member in role.members:
                await member.remove_roles(role)

    for i in range(min(3, len(sorted_users))):
        user_id = int(sorted_users[i][0])
        member = guild.get_member(user_id)

        if member and roles[i]:
            await member.add_roles(roles[i])

@bot.command()
async def match(ctx, player1: discord.Member, player2: discord.Member, winner: discord.Member):
    if ctx.channel.id != MATCH_CHANNEL_ID:
        return

    if player1.id == player2.id:
        return await ctx.send("❌ You cannot play against yourself.")

    if winner.id not in [player1.id, player2.id]:
        return await ctx.send("❌ Winner must be one of the players.")

    points = load_points()
    matches = load_matches()

    today = str(datetime.date.today())

    ids = sorted([str(player1.id), str(player2.id)])
    pair_key = f"{ids[0]}-{ids[1]}"

    if today not in matches:
        matches[today] = {}

    if pair_key not in matches[today]:
        matches[today][pair_key] = 0

    if matches[today][pair_key] >= 3:
        return await ctx.send(
            f"❌ {player1.mention} and {player2.mention} already played 3 matches today."
        )

    for player in [player1, player2]:
        if str(player.id) not in points:
            points[str(player.id)] = 0

    if winner.id == player1.id:
        loser = player2
        points[str(player1.id)] += 10
        points[str(player2.id)] -= 10

    else:
        loser = player1
        points[str(player2.id)] += 10
        points[str(player1.id)] -= 10

    points[str(player1.id)] = max(0, points[str(player1.id)])
    points[str(player2.id)] = max(0, points[str(player2.id)])

    matches[today][pair_key] += 1

    save_points(points)
    save_matches(matches)

    await update_roles(ctx.guild)

    await ctx.send(
        f"🏆 {winner.mention} wins +10 points!\n"
        f"💀 {loser.mention} loses 10 points.\n"
        f"📊 daily match limit : {matches[today][pair_key]}/3"
    )

@bot.command()
async def leaderboard(ctx):
    if ctx.channel.id != LEADERBOARD_CHANNEL_ID:
        return

    points = load_points()

    if not points:
        return await ctx.send("No data yet ❌")

    sorted_users = sorted(points.items(), key=lambda x: x[1], reverse=True)

    msg = "🏆 Leaderboard:\n\n"

    for i, (user_id, score) in enumerate(sorted_users[:10], start=1):
        member = ctx.guild.get_member(int(user_id))
        name = member.name if member else "Unknown"
        msg += f"{i}. {name} - {score} pts\n"

    await ctx.send(msg)

@tasks.loop(hours=2)
async def auto_leaderboard():
    channel = bot.get_channel(LEADERBOARD_CHANNEL_ID)
    if not channel:
        return

    points = load_points()

    if not points:
        return

    sorted_users = sorted(points.items(), key=lambda x: x[1], reverse=True)

    msg = "🏆 Leaderboard:\n\n"

    for i, (user_id, score) in enumerate(sorted_users[:10], start=1):
        member = channel.guild.get_member(int(user_id))
        name = member.name if member else "Unknown"
        msg += f"{i}. {name} - {score} pts\n"

    await channel.send(msg)

@auto_leaderboard.before_loop
async def before_auto_leaderboard():
    await bot.wait_until_ready()
    await asyncio.sleep(7200)

@bot.command()
@commands.has_permissions(administrator=True)
async def resetpoints(ctx):
    save_points({})
    save_matches({})
    await update_roles(ctx.guild)
    await ctx.send("🗑️ All points and match history have been reset.")

# ==============================
# MODERATION
# ==============================
@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    await ctx.channel.purge(limit=amount + 1)

@bot.command()
@commands.has_permissions(manage_messages=True)
async def clean(ctx, amount: int = 50):
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"🧹 Cleaned {len(deleted)-1} messages", delete_after=3)

# ==============================
# EVENTS
# ==============================
@bot.event
async def on_member_join(member):
    await member.send(f"Welcome to the server {member.name}")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    if any(word in message.content.lower() for word in bad_words):
        await message.delete()
        await message.channel.send(
            f"{message.author.mention} - dont use that language."
        )

    await bot.process_commands(message)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

    if not auto_news.is_running():
        auto_news.start()

    if not send_birthday.is_running():
        send_birthday.start()

    if not auto_leaderboard.is_running():
        auto_leaderboard.start()

# ==============================
# RUN BOT
# ==============================
bot.run(TOKEN)

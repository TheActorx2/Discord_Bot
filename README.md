# 🤖 Discord Bot

A powerful and modular Discord bot built using Python and `discord.py`.

## ✨ Features

* 📰 Auto News System (updates every 2 hours)
* 🎂 Monthly Birthday Role Mentions
* 🛡️ Moderation System (bad words filter)
* 🧹 Clear & Clean Commands
* 🎮 Match System with Points
* 🏆 Leaderboard (auto + manual)
* 🔄 Auto Role Rewards for Top Players

---

## ⚙️ Commands

### 📢 General

* `!news` → Get latest news

### 🧹 Moderation

* `!clear <number>` → Delete messages
* `!clean <number>` → Clean messages with confirmation

### 🎮 Game System

* `!match @player1 @player2 @winner` → Record match result
* `!leaderboard` → Show top players

### 🔧 Admin

* `!resetpoints` → Reset all player points

---

## 🚀 Features in Background

* Auto news posting every 2 hours
* Auto leaderboard updates
* Monthly birthday role mentions
* Anti-spam & bad words filter

---

## 🔐 Environment Variables

Create a `.env` file and add:

```
DISCORD_TOKEN=your_token_here
```

---

## ▶️ Run Locally

```bash
pip install -r requirements.txt
python bot.py
```

---

## 🌐 Deployment

You can deploy this bot using:

* Railway (recommended)
* Render

---

## 📌 Notes

* Make sure the bot has proper permissions
* Enable `Message Content Intent` in Discord Developer Portal

---

## ❤️ Made With

* Python 🐍
* discord.py
* Love & caffeine ☕

---

## 👑 Author

TheActorX2

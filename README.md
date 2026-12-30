# Discord bot in Python

A small Discord bot, ready to run and easy to change. It answers in English or Portuguese, following each person's own app. It fits Sura's Free plan.

## Put it online

1. Get a token: create an application in the [Discord Developer Portal](https://discord.com/developers/applications), open **Bot** and click **Reset Token**.
2. Publish this folder on [Sura](https://suracloud.dev) and set the variable `DISCORD_TOKEN` to the token.
3. Add the bot to your server: in the portal, open **OAuth2**, mark `bot` and `applications.commands`, and open the link it makes. Then type `/help` in the server.

Never put the token in the code: whoever has it controls the bot.

## Run it on your computer

```sh
pip install -r requirements.txt
DISCORD_TOKEN=... python bot.py
```

## Make it yours

The commands and what the bot says are in `bot.py`. Copy a command, change it and deploy again.

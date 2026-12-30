import asyncio
import logging
import os
import random
import signal
import sys
from datetime import datetime, timezone

import discord
from discord import app_commands

log = logging.getLogger("bot")

# What the bot says. Each person reads it in the language of their own Discord.
TEXTS = {
    "en": {
        "help": "Here is what I can do:",
        "pong": "Pong! {ms} ms",
        "rolled": "🎲 You rolled **{n}** (1 to {sides})",
        "again": "Roll again",
        "failed": "Something went wrong. Try again in a moment.",
    },
    "pt": {
        "help": "Isto é o que eu sei fazer:",
        "pong": "Pong! {ms} ms",
        "rolled": "🎲 Você tirou **{n}** (de 1 a {sides})",
        "again": "Rolar de novo",
        "failed": "Algo deu errado. Tente de novo daqui a pouco.",
    },
}

# Names and descriptions of the commands, for people whose Discord is in Portuguese.
PORTUGUESE = {
    "help": "ajuda",
    "What this bot can do": "O que este bot sabe fazer",
    "Check that the bot is awake": "Vê se o bot está acordado",
    "roll": "dado",
    "Roll a die": "Rola um dado",
    "sides": "lados",
    "How many sides (6 if empty)": "Quantos lados (6 se vazio)",
}


def portuguese(interaction: discord.Interaction) -> bool:
    return interaction.locale is discord.Locale.brazil_portuguese


def text(interaction: discord.Interaction) -> dict[str, str]:
    return TEXTS["pt" if portuguese(interaction) else "en"]


class Translator(app_commands.Translator):
    async def translate(self, string, locale, context):
        return PORTUGUESE.get(string.message) if locale is discord.Locale.brazil_portuguese else None


class Bot(discord.Client):
    def __init__(self) -> None:
        # Slash commands only need guilds: no privileged intent to turn on in the Developer Portal.
        super().__init__(intents=discord.Intents(guilds=True))
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self) -> None:
        self.add_dynamic_items(RollAgain)
        await self.tree.set_translator(Translator())
        # Replaces the bot's list of commands with the ones in this file.
        synced = await self.tree.sync()
        log.info("Commands: %s", " ".join(f"/{c.name}" for c in synced))

    async def on_ready(self) -> None:
        log.info("Online as %s, in %d server(s)", self.user, len(self.guilds))


bot = Bot()


# To add a command: copy one of these, change it, deploy.
@bot.tree.command(name="help", description="What this bot can do")
async def help_command(interaction: discord.Interaction) -> None:
    lines = [text(interaction)["help"]]
    for command in bot.tree.get_commands():
        name, description = command.name, command.description
        if portuguese(interaction):
            name, description = PORTUGUESE.get(name, name), PORTUGUESE.get(description, description)
        lines.append(f"**/{name}** · {description}")
    await interaction.response.send_message("\n".join(lines), ephemeral=True)


@bot.tree.command(name="ping", description="Check that the bot is awake")
async def ping(interaction: discord.Interaction) -> None:
    ms = max(0, round((datetime.now(timezone.utc) - interaction.created_at).total_seconds() * 1000))
    await interaction.response.send_message(text(interaction)["pong"].format(ms=ms))


@bot.tree.command(name="roll", description="Roll a die")
@app_commands.describe(sides="How many sides (6 if empty)")
async def roll(interaction: discord.Interaction, sides: app_commands.Range[int, 2, 1000] = 6) -> None:
    await interaction.response.send_message(**roll_message(interaction, sides))


def roll_message(interaction: discord.Interaction, sides: int) -> dict:
    t = text(interaction)
    view = discord.ui.View(timeout=None)
    view.add_item(RollAgain(sides, t["again"]))
    return {"content": t["rolled"].format(n=random.randint(1, sides), sides=sides), "view": view}


# The number of sides goes in the button's id, so old buttons still work after a deploy.
class RollAgain(discord.ui.DynamicItem[discord.ui.Button], template=r"roll:(?P<sides>\d+)"):
    def __init__(self, sides: int, label: str = "🎲") -> None:
        super().__init__(discord.ui.Button(label=label, custom_id=f"roll:{sides}"))
        self.sides = sides

    @classmethod
    async def from_custom_id(cls, interaction, item, match):
        return cls(int(match["sides"]))

    async def callback(self, interaction: discord.Interaction) -> None:
        await interaction.response.edit_message(**roll_message(interaction, self.sides))


@bot.tree.error
async def on_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError) -> None:
    log.error("A command failed", exc_info=error)
    send = interaction.followup.send if interaction.response.is_done() else interaction.response.send_message
    try:
        await send(text(interaction)["failed"], ephemeral=True)
    except discord.HTTPException:
        pass


async def main(token: str) -> None:
    async with bot:
        running = asyncio.create_task(bot.start(token))
        # A deploy or a stop sends SIGTERM: leave Discord before going.
        for sig in (signal.SIGTERM, signal.SIGINT):
            try:
                asyncio.get_running_loop().add_signal_handler(sig, running.cancel)
            except NotImplementedError:  # Windows, where Ctrl+C already stops it
                pass
        try:
            await running
        except asyncio.CancelledError:
            log.info("Shutting down")


if __name__ == "__main__":
    discord.utils.setup_logging()
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token:
        sys.exit(
            "DISCORD_TOKEN is missing. Add it in Variables and deploy again.\n"
            "Falta DISCORD_TOKEN. Adicione em Variáveis e publique de novo."
        )
    try:
        asyncio.run(main(token))
    except discord.LoginFailure:
        sys.exit(
            "Discord refused DISCORD_TOKEN. Make a new one in the Developer Portal, under Bot.\n"
            "O Discord recusou o DISCORD_TOKEN. Gere outro no Developer Portal, em Bot."
        )

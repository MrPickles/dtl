import logging
import os
import subprocess
import sys
from datetime import datetime

import discord
import humanize
from dotenv import load_dotenv

from dtl.bot import LeagueBot
from dtl.commands import spongebob_command

logger = logging.getLogger(__name__)


def _resolve_commit_sha() -> str:
    commit_sha = os.getenv("COMMIT_SHA", "unknown")
    if commit_sha == "unknown":
        try:
            commit_sha = subprocess.check_output(
                ["git", "rev-parse", "--short", "HEAD"], text=True
            ).strip()
        except (OSError, subprocess.CalledProcessError) as exc:
            logger.debug("Could not determine git commit SHA: %s", exc)
    return commit_sha


def entrypoint():
    load_dotenv()
    debug = os.getenv("ENV") == "development"
    token = os.getenv("BOT_TOKEN")

    logging.basicConfig(level=logging.INFO)

    if token is None:
        logger.error("Specify a token you silly!")
        sys.exit(1)

    commit_sha = _resolve_commit_sha()

    bot = LeagueBot(debug)
    bot.tree.add_command(spongebob_command)

    @bot.tree.command(name="health", description="Get vitals about the bot")
    async def health_command(interaction: discord.Interaction):
        uptime = datetime.now() - interaction.client.start_time
        uptime_str = humanize.precisedelta(uptime, minimum_unit="seconds")

        embed = discord.Embed(title="Bot Health", color=discord.Color.green())
        embed.add_field(name="Build Hash", value=commit_sha, inline=False)
        embed.add_field(name="Uptime", value=uptime_str, inline=False)

        await interaction.response.send_message(embed=embed)

    logger.info("Starting bot!")
    bot.run(token)


if __name__ == "__main__":
    entrypoint()

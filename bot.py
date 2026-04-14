import os
from pathlib import Path

from dotenv import load_dotenv


def _normalize_dotenv_file(path: str = ".env") -> None:
    """Rewrite .env as UTF-8 so python-dotenv can read it (fixes UTF-16 / BOM saves from editors)."""
    p = Path(path)
    if not p.is_file():
        return
    raw = p.read_bytes()
    if not raw:
        return
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = None
        for enc in ("utf-16", "utf-16-le", "utf-16-be"):
            try:
                text = raw.decode(enc)
                break
            except UnicodeDecodeError:
                continue
        if text is None:
            raise
    if "\x00" in text:
        text = text.replace("\x00", "")
    p.write_text(text.strip() + "\n", encoding="utf-8", newline="\n")


_normalize_dotenv_file()
load_dotenv()

import discord

from memory_store import get_user_vibe, set_user_vibe
from music_agent import get_recommendation


def _env_token() -> str:
    raw = os.getenv("DISCORD_TOKEN") or os.getenv("TOKEN") or ""
    return raw.strip().strip('"').strip("'")


TOKEN = _env_token()

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready() -> None:
    print(f"Logged in as {client.user} (id={client.user.id})")
    print("Bot is ready.")


@client.event
async def on_message(message: discord.Message) -> None:
    if message.author == client.user:
        return

    user_id = str(message.author.id)

    if message.content.startswith("$setvibe"):
        vibe = message.content.replace("$setvibe", "", 1).strip()
        if not vibe:
            await message.channel.send("Usage: $setvibe <your vibe>")
            return
        set_user_vibe(user_id, vibe)
        await message.channel.send(f"Vibe set to: {vibe} \U0001F3A7")
        return

    if message.content.startswith("$vibe"):
        vibe = get_user_vibe(user_id)
        await message.channel.send(f"Your current vibe is: {vibe} \U0001F3A7")
        return

    if message.content.startswith("$recommend"):
        vibe = get_user_vibe(user_id)
        user_input = (
            f"Vibe: {vibe}\n"
            "Suggest the single next best song for this vibe (easy to find on YouTube)."
        )
        response = await get_recommendation(user_input)
        await message.channel.send(response)
        return


def main() -> None:
    if not TOKEN:
        raise RuntimeError("DISCORD_TOKEN is missing. Add it to your .env file.")
    if TOKEN in ("your_discord_bot_token_here", "paste_token_here"):
        raise RuntimeError("Replace DISCORD_TOKEN in .env with your real bot token from the Discord Developer Portal.")
    try:
        client.run(TOKEN)
    except discord.LoginFailure as exc:
        raise RuntimeError(
            "Discord login failed (401). Your DISCORD_TOKEN is invalid, revoked, or has extra characters. "
            "In the Developer Portal open your application → Bot → Reset Token, paste the new token into .env, "
            "and save the file as UTF-8 with no quotes or spaces around the value."
        ) from exc
    except discord.PrivilegedIntentsRequired as exc:
        raise RuntimeError(
            "Discord blocked privileged intents. Open https://discord.com/developers/applications/ → "
            "your bot → Bot → Privileged Gateway Intents → enable Message Content Intent "
            "(required for $ text commands in servers). Save, then restart the bot."
        ) from exc


if __name__ == "__main__":
    main()

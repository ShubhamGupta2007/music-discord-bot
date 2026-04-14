# music-discord-bot

Starter Discord music bot scaffold with a simple queue-based music agent.

## Project structure

- `bot.py` - bot entry point and command registration
- `llm_recommernder.py` - calling openai with LangChain
- `music_agent.py` - voice/music logic
- `memory_store.py` - in-memory queue/history store
- `prompts.py` - prompt/help text constants
- `.env` - local environment variables
- `requirements.txt` - Python dependencies

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:
  ```bash
   pip install -r requirements.txt
  ```
3. Set your Discord bot token in `.env`.
4. Make sure `ffmpeg` is installed and available in your PATH.
5. Run the bot:
  ```bash
   python bot.py
  ```

## Commands

- `$vibe` - returns the current vibe
- `$setvibe <user input>` - sets the vibe
- `$recommend` - use llm to recomend the song using user history, vibe etc.


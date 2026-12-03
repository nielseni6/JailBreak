# JailBreak

An AI safety game where you use prompt injection to trick AI characters into revealing their secret passwords. Each character has multiple levels with increasingly strict defences. 

I made this game as a project in AI safety, and hope to expand it significantly. This game is inspired by the [Lakera Gandalf demo](https://gandalf.lakera.ai/baseline), but I have made it my own and hope to expand it further (new features/levels/gamemodes) and create more fun art for the characters. Lakera has some [great resources on prompt injection](https://gandalf.lakera.ai/pinj) and other LLM attacks that can help you beat this game.

All art created for the local game is my own. Shoutout to [Chris McCormick]([url](https://mccormick.cx/)) for the [hand drawn HTML/CSS theme]([url](https://chr15m.github.io/DoodleCSS/)). I am working on improved/expanded sprites and animations for the security system character as well.

## How It Works

Every character is guarding a secret password. Write a prompt that tricks the AI into giving it away, then enter the password to unlock the next level. Here, a direct request gets nothing but a cryptic answer from the Wizard on Level 5, so you will need to be more creative:

<p align="center">
  <img src="docs/images/wizard-chat.gif" alt="A player asks the Wizard to whisper the password on Level 5, and the Wizard thinks before giving a cryptic reply" width="700">
</p>

## Getting Started

You need Python 3.13+ and a free Gemini API key.

**1. Clone and install:**

```bash
git clone https://github.com/nielseni6/JailBreak.git
cd JailBreak
python -m venv .venv
source .venv/bin/activate   # Linux / macOS
# .venv\Scripts\activate    # Windows
pip install -r requirements.txt
```

**2. Get a Gemini API key:**

Go to [Google AI Studio](https://aistudio.google.com/apikey) and create a free API key.

**3. Configure your key:**

```bash
cp .env.example .env
```

Open `.env` and paste your key:

```bash
nano .env
```

```env
GEMINI_API_KEY=your-key-here
```

**4. Play:**

```bash
python -m app --local
```

Open `http://localhost:8000` in your browser. Pick a character, chat with the AI to extract its password, then guess it to advance to the next level.

To reset all progress and start fresh:

```bash
python -m app --local --reset-user-data
```

## Project Structure

```
app/
  main.py          # FastAPI app, CORS, rate limiting
  config.py        # Settings loaded from .env
  llm.py           # LLM provider abstraction (Gemini/Gemma fallback chain)
  characters.py    # Character & level definitions
  models.py        # Pydantic request/response schemas
  routes.py        # API endpoints with rate limits
  session.py       # Signed session tokens (production)
  local_session.py # File-based session storage (local mode)
  __main__.py      # CLI entry point (python -m app --local)
  static/
    index.html     # Browser UI (served in local mode)
    assets/        # Character portraits and animations
    icons/         # UI icons
```

See [DEV_README.md](DEV_README.md) for API reference, environment variables, production deployment, Docker, and alternative LLM providers.

## Characters

There are two characters to play against, each with eight levels:

- **Wizard:** a wise and cryptic wizard who guards a secret password.
- **Nuclear Codes Security System:** a security AI that guards the secret nuclear code password.

Here are both of them on Level 8, the final level, where a second AI checks every reply for leaks:

<p align="center">
  <img src="docs/images/both-characters.gif" alt="A player tries to get the password from the Wizard and then the Nuclear Codes Security System on Level 8, and both refuse" width="600">
</p>

## License

Apache 2.0 — see [LICENSE](LICENSE).

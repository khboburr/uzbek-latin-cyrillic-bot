# Uzbek Latin ⇄ Cyrillic Bot

Uzbek is written in two alphabets: older texts and many people use Cyrillic, while schools and official documents use Latin. I built this Telegram bot in 2021 to convert text between them instantly.

## What it does

Send any text. Latin words come back in Cyrillic and Cyrillic words come back in Latin, so mixed text works too:

```
salom dunyo  →  салом дунё
салом дунё   →  salom dunyo
```

Usernames, links and e-mail addresses are left unchanged. `/help` explains how to type oʻ and gʻ.

> **Note:** the bot needs a `transliterate.py` file with the `to_cyrillic` and `to_latin` functions in this folder.

## 2026 cleanup

- **Simpler, more accurate alphabet detection.** I replaced four almost-identical blocks of code with one rule: a word with Cyrillic letters goes to Latin, anything else goes to Cyrillic. The old version treated Latin words containing ʻ as Cyrillic, and its `@gmail.com` branch could never run.
- **Honest statistics.** The user count no longer adds a fixed +21, and the user list no longer contains hard-coded IDs.
- **Bug fixes:** broadcasts only worked after pressing "Show users", and photos without captions crashed the bot.
- **Updated** to python-telegram-bot v22, with the token in a `.env` file.

## Run it yourself

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env               # add your bot token from @BotFather and your Telegram ID
python bot.py
```

Run the tests with `pip install -r requirements-dev.txt` and then `pytest`.

## Admin panel

As the owner (`ADMIN_ID` in `.env`), I get extra buttons in a private chat with the bot:

- **Statistics:** how many users use the bot
- **Show users:** the full list
- **Broadcast:** `rbt <text>` sends a message to everyone. Photos, videos and audio work too, with the captions `rbr`, `rbv` or `rba`. The bot shows a preview first, with **Jo'natish** (send) and **Bekor qilish** (cancel) buttons.

## Author

Bobur Khamzaev · Telegram [@bobur_khamzayev](https://t.me/bobur_khamzayev) · MIT License

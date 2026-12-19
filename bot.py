"""Latin <-> Cyrillic Bot (2021, cleaned up in 2026).

Send any Uzbek text: Latin words are converted to Cyrillic and Cyrillic
words to Latin. Usernames, links and e-mail addresses are left unchanged.
Needs transliterate.py (to_cyrillic / to_latin) in the same folder.
"""
import asyncio
import logging
import os
import re
import sqlite3

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup
from telegram.error import TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from transliterate import to_cyrillic, to_latin  # local file, see README

load_dotenv()
logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger(__name__)

ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))  # your own Telegram user id
DB_PATH = os.getenv("DB_PATH", "chats.db")
TELEGRAM_LIMIT = 4096

CONFIRM_KEYBOARD = InlineKeyboardMarkup(
    [[
        InlineKeyboardButton("Jo'natish", callback_data="broadcast:send"),
        InlineKeyboardButton("Bekor qilish", callback_data="broadcast:cancel"),
    ]]
)
MEDIA_PREFIX = {"rbr": "photo", "rbv": "video", "rba": "audio"}

CHAT_WORD = "users"
LIST_BUTTON = "Show users"
ADMIN_KEYBOARD = ReplyKeyboardMarkup([["Statistics"], [LIST_BUTTON]], resize_keyboard=True)


# ---------------------------------------------------------------------------
# Storage: every chat that talks to the bot, so the admin can see stats and
# send announcements. INSERT OR IGNORE keeps one row per chat.
# ---------------------------------------------------------------------------
def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS chats ("
            "chat_id INTEGER PRIMARY KEY, name TEXT, username TEXT)"
        )


def save_chat(chat_id, name, username):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO chats VALUES (?, ?, ?)", (chat_id, name, username)
        )


def all_chats():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute(
            "SELECT chat_id, name, username FROM chats ORDER BY chat_id"
        ).fetchall()


def is_admin(update):
    user = update.effective_user
    return user is not None and user.id == ADMIN_ID


async def send_long(message, text):
    """Telegram rejects messages over 4096 characters, so send them in parts."""
    for start in range(0, len(text), TELEGRAM_LIMIT):
        await message.reply_text(text[start:start + TELEGRAM_LIMIT])


# ---------------------------------------------------------------------------
# Admin panel: statistics, list of chats, and broadcasts.
#   rbt <text>                  -> broadcast a text message
#   photo/video/audio with caption "rbr|rbv|rba <caption>" -> broadcast media
# The bot shows a preview with "Jo'natish" (send) / "Bekor qilish" (cancel).
# ---------------------------------------------------------------------------
async def send_content(bot, chat_id, kind, payload, caption=None, reply_markup=None):
    if kind == "text":
        await bot.send_message(chat_id, payload, reply_markup=reply_markup)
    elif kind == "photo":
        await bot.send_photo(chat_id, payload, caption=caption, reply_markup=reply_markup)
    elif kind == "video":
        await bot.send_video(chat_id, payload, caption=caption, reply_markup=reply_markup)
    elif kind == "audio":
        await bot.send_audio(chat_id, payload, caption=caption, reply_markup=reply_markup)


async def handle_admin_text(update, context):
    """Handle admin buttons. Returns True if the message was an admin command."""
    if not is_admin(update) or update.effective_chat.type != "private":
        return False
    text = update.message.text
    if text == "Statistics":
        await update.message.reply_text(
            f"📈Statistics:\n\nNumber of {CHAT_WORD} - {len(all_chats())}",
            reply_markup=ADMIN_KEYBOARD,
        )
    elif text == LIST_BUTTON:
        lines = [
            f"{chat_id} | {name or '-'} | {'@' + username if username else '-'}"
            for chat_id, name, username in all_chats()
        ]
        await send_long(update.message, "\n".join(lines) or "Empty")
    elif text.startswith("rbt "):
        context.bot_data["broadcast"] = ("text", text[4:], None)
        await update.message.reply_text(text[4:], reply_markup=CONFIRM_KEYBOARD)
    else:
        return False
    return True


async def admin_media(update, context):
    """Admin sends media with a rbr/rbv/rba caption to prepare a broadcast."""
    message = update.message
    caption = message.caption or ""
    kind = MEDIA_PREFIX.get(caption[:3])
    file_id = None
    if kind == "photo" and message.photo:
        file_id = message.photo[-1].file_id
    elif kind == "video" and message.video:
        file_id = message.video.file_id
    elif kind == "audio" and message.audio:
        file_id = message.audio.file_id

    if is_admin(update) and file_id:
        context.bot_data["broadcast"] = (kind, file_id, caption[4:])
        await send_content(
            context.bot, message.chat_id, kind, file_id, caption[4:], CONFIRM_KEYBOARD
        )
        return True
    return False


async def broadcast_button(update, context):
    query = update.callback_query
    await query.answer()
    if not is_admin(update):
        return
    await query.message.delete()
    pending = context.bot_data.pop("broadcast", None)
    if query.data == "broadcast:cancel" or pending is None:
        await context.bot.send_message(ADMIN_ID, "⬅️Back", reply_markup=ADMIN_KEYBOARD)
        return

    kind, payload, caption = pending
    sent = failed = 0
    for chat_id, _, _ in all_chats():
        try:
            await send_content(context.bot, chat_id, kind, payload, caption)
            sent += 1
        except TelegramError as error:
            failed += 1
            log.warning("Could not send to %s: %s", chat_id, error)
        await asyncio.sleep(0.05)  # stay under Telegram's flood limits
    await context.bot.send_message(
        ADMIN_ID, f"✅ Sent: {sent}\n❌ Failed: {failed}", reply_markup=ADMIN_KEYBOARD
    )


async def developer(update, context):
    await update.message.reply_text("👨‍💻: @bobur_khamzayev")


# ---------------------------------------------------------------------------
# Bot logic
# ---------------------------------------------------------------------------
KEEP_AS_IS = re.compile(r"@|/|\.com|https?://|www\.", re.IGNORECASE)
CYRILLIC = re.compile("[\u0400-\u04FF]")

START_TEXT = (
    "Salom, {name}, matnlarni LATIN-KRILL, KRILL-LATIN ga o'girib beruvchi "
    "botimizga xush kelibsiz, matningizni yuboring.\n\n"
    "Botga xabarni qanday yuborishni bilish uchun /help buyrug'ini yuboring \n\n"
    "🤖Yanada ko'proq botlar: @FOUND_it"
)
HELP_TEXT = (
    "1.Yuborayotgan matningizdagi <<O'>>,<<o'>>,<<G'>>,<<g'>> harflarni "
    "ishlatishda <<'>> belgisidan foydalaning.\n"
    "2.Tutuq belgisi uchun <<`>> belgisidan foydalaning."
)
ONLY_TEXT = "Kechirasiz, menga faqatgina matn yuboring"


def convert_word(word):
    if KEEP_AS_IS.search(word):
        return word  # usernames, links, e-mails
    return to_latin(word) if CYRILLIC.search(word) else to_cyrillic(word)


def convert_text(text):
    return " ".join(convert_word(word) for word in text.split(" "))


def keyboard_for(update):
    return ADMIN_KEYBOARD if is_admin(update) else None


async def start(update, context):
    user = update.effective_user
    save_chat(user.id, user.first_name, user.username)
    await update.message.reply_text(
        START_TEXT.format(name=user.mention_html()),
        parse_mode="HTML",
        reply_markup=keyboard_for(update),
    )


async def help_command(update, context):
    await update.message.reply_text(HELP_TEXT)


async def on_text(update, context):
    if await handle_admin_text(update, context):
        return
    user = update.effective_user
    save_chat(user.id, user.first_name, user.username)
    await send_long(update.message, convert_text(update.message.text))


async def on_media(update, context):
    if not await admin_media(update, context):
        await update.message.reply_text(ONLY_TEXT)


def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise SystemExit("Set BOT_TOKEN in a .env file (see .env.example).")
    init_db()

    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("developer", developer))
    app.add_handler(CallbackQueryHandler(broadcast_button, pattern="^broadcast:"))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    app.add_handler(MessageHandler(filters.PHOTO | filters.VIDEO | filters.AUDIO, on_media))
    app.run_polling()


if __name__ == "__main__":
    main()

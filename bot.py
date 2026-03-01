
import os
import asyncio
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)
from deep_translator import GoogleTranslator

TOKEN = os.getenv("BOT_TOKEN")
AUTO_DELETE = int(os.getenv("AUTO_DELETE_SECONDS", 20))

SUPPORTED_LANGS = {
    "en": "English",
    "ar": "Arabic",
    "fr": "French",
    "es": "Spanish",
    "de": "German",
    "tr": "Turkish",
    "ru": "Russian",
    "it": "Italian"
}

locked_messages = set()


async def translate(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.message.from_user.is_bot:
        return

    if not update.message.reply_to_message:
        await update.message.reply_text("Reply to a message to translate.")
        return

    original_text = update.message.reply_to_message.text
    if not original_text:
        await update.message.reply_text("No text found.")
        return

    target_lang = context.args[0] if context.args else "en"

    if target_lang not in SUPPORTED_LANGS:
        await update.message.reply_text(
            f"Unsupported language. Available: {', '.join(SUPPORTED_LANGS.keys())}"
        )
        return

    try:
        translated = GoogleTranslator(source="auto", target=target_lang).translate(original_text)

        sent = await update.message.reply_text(
            f"🌍 {SUPPORTED_LANGS[target_lang]} Translation:\n\n"
            f"{translated}\n\n"
            f"🗑 Auto deletes in {AUTO_DELETE}s\n"
            f"Reply /lock to keep."
        )

        asyncio.create_task(auto_delete(sent, context))

    except Exception as e:
        print("Error:", e)
        await update.message.reply_text("Translation failed.")


async def auto_delete(message, context):
    await asyncio.sleep(AUTO_DELETE)

    if message.message_id not in locked_messages:
        try:
            await context.bot.delete_message(
                chat_id=message.chat_id,
                message_id=message.message_id
            )
        except:
            pass


async def lock(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if not update.message.reply_to_message:
        return

    msg_id = update.message.reply_to_message.message_id
    locked_messages.add(msg_id)

    await update.message.reply_text("🔒 Message locked.")


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler(["translate", "t"], translate))
    app.add_handler(CommandHandler("lock", lock))

    print("Bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()

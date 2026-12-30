"""Telegram bot: send notes and photos, then /report."""
import asyncio, os, tempfile
from pathlib import Path
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters

load_dotenv()
import core

ALLOWED = {int(x) for x in os.getenv("ALLOWED_USER_IDS", "").split(",") if x.strip()}
WORKDIR = Path(tempfile.mkdtemp())

def session(ctx):
    return ctx.user_data.setdefault("s", {"notes": [], "photos": []})

async def start(update, ctx):
    await update.message.reply_text(
        "Send voice notes, text or photos from site, then /report. /new clears.")

async def new(update, ctx):
    ctx.user_data.clear()
    await update.message.reply_text("Cleared.")

async def voice(update, ctx):
    msg = update.message
    media = msg.voice or msg.audio
    status = await msg.reply_text("⏳ Listening to your voice note...")
    path = WORKDIR / f"{media.file_unique_id}.ogg"
    if msg.audio and msg.audio.file_name:
        path = path.with_suffix(Path(msg.audio.file_name).suffix)
    await (await media.get_file()).download_to_drive(path)
    try:
        text = await asyncio.to_thread(core.transcribe, path)
    finally:
        path.unlink(missing_ok=True)
    session(ctx)["notes"].append(text)
    await status.edit_text(f"Heard: {text[:3500]}\n\nSend a correction if that is wrong.")

async def text(update, ctx):
    session(ctx)["notes"].append(update.message.text)
    await update.message.reply_text("Noted.")

async def photo(update, ctx):
    msg = update.message
    pic = msg.photo[-1]
    path = WORKDIR / f"{pic.file_unique_id}.jpg"
    await (await pic.get_file()).download_to_drive(path)
    s = session(ctx)
    s["photos"].append((str(path), msg.caption or ""))
    if msg.caption:
        s["notes"].append(f"Photo caption: {msg.caption}")
    await msg.reply_text("Photo added.")

async def report(update, ctx):
    s = session(ctx)
    if not s["notes"]:
        return await update.message.reply_text("Send some notes first.")
    status = await update.message.reply_text("⏳ Writing your report...")
    data = await asyncio.to_thread(core.extract, "\n".join(s["notes"]))
    out = WORKDIR / f"report-{update.effective_user.id}.pdf"
    core.make_pdf(data, str(out), s["photos"])
    with out.open("rb") as f:
        await update.message.reply_document(f, filename="site-report.pdf")
    await status.edit_text("✅ Report ready.")
    gaps = core.missing(data)
    if gaps:
        await update.message.reply_text(
            f"Missing: {', '.join(gaps)}. Send the details and /report again.")

async def on_error(update, ctx):
    print("Error:", repr(ctx.error))
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text("That failed. Please try again.")

def main():
    app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
    who = filters.User(user_id=ALLOWED) if ALLOWED else filters.ALL
    for name, fn in [("start", start), ("new", new), ("report", report)]:
        app.add_handler(CommandHandler(name, fn, filters=who))
    app.add_handler(MessageHandler(who & (filters.VOICE | filters.AUDIO), voice))
    app.add_handler(MessageHandler(who & filters.PHOTO, photo))
    app.add_handler(MessageHandler(who & filters.TEXT & ~filters.COMMAND, text))
    app.add_error_handler(on_error)
    app.run_polling()

if __name__ == "__main__":
    main()

import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from groq import Groq
from supabase import create_client, Client

# إعدادات من Environment Variables
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

groq_client = Groq(api_key=GROQ_API_KEY)
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

WELCOME_MESSAGE = """
👋 *أهلاً بيك في بوت خاوتي!* 🤖

أنا مساعدك الذكي في *الاستشارات الاستراتيجية* للمشاريع في الجزائر 🇩🇿

📋 *الخدمات المتاحة:*
• 🎁 *دليل PDF مجاني*
• 💬 *استشارة 15 دقيقة مجانية*

💰 *السعر:* 29,000 د.ج (قسطين: 12,000 + 17,000)

*اختار خدمة:*
"""

def save_user(telegram_id, username, full_name, phone):
    try:
        supabase.table("users").upsert({
            "telegram_id": telegram_id,
            "username": username or "",
            "full_name": full_name,
            "phone": phone,
        }).execute()
    except Exception as e:
        logger.error(f"Error: {e}")

def get_ai_response(message):
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": "أنت خبير استراتيجي جزائري. تتحدث باللهجة الجزائرية."},
                      {"role": "user", "content": message}],
            temperature=0.7, max_tokens=1024,
        )
        return response.choices[0].message.content
    except:
        return "عذراً، حدث خطأ. جرب مرة أخرى."

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎁 دليل PDF مجاني", callback_data="pdf")],
        [InlineKeyboardButton("💬 استشارة مجانية", callback_data="consult")],
        [InlineKeyboardButton("📞 تواصل معنا", callback_data="contact")],
    ]
    await update.message.reply_text(WELCOME_MESSAGE, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "pdf":
        await query.edit_message_text("🎁 سنوصلك بالدليل قريباً!", parse_mode="Markdown")
    elif query.data == "consult":
        await query.edit_message_text("💬 راسلنا مباشرة: @saimed004", parse_mode="Markdown")
    elif query.data == "contact":
        await query.edit_message_text("📞 Telegram: @saimed004\nInstagram: @khawti.dz", parse_mode="Markdown")

async def chat_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id, user.username, user.full_name or "", "")
    await update.message.chat.send_action(action="typing")
    response = get_ai_response(update.message.text)
    await update.message.reply_text(response, parse_mode="Markdown")

def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(menu_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_handler))
    logger.info("🤖 Bot is running...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
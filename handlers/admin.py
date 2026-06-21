from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    ContextTypes,
    CallbackQueryHandler,
    ConversationHandler,
    MessageHandler,
    CommandHandler,
    filters,
)
from keyboards.admin_keyboard import admin_menu
from services.admin_service import AdminService
from services.offer_service import OfferService
from handlers.offers import build_offer_text, active_offer_keyboard
from database import get_db

OFFER_TYPE = 1
OFFER_AMOUNT = 2
OFFER_CITY = 3
OFFER_RATE = 4
SET_CHANNEL = 5


async def start_admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    # اولین نفر خودکار ادمین می‌شود
    if AdminService.count_admins() == 0:
        AdminService.add_admin(
            user.id, user.full_name or user.first_name or "")

    if not AdminService.is_admin(user.id):
        await update.message.reply_text("⛔ دسترسی ندارید.")
        return

    await update.message.reply_text("پنل مدیریت", reply_markup=admin_menu())


async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if not AdminService.is_admin(query.from_user.id):
        await query.message.reply_text("⛔ دسترسی ندارید.")
        return ConversationHandler.END

    if data == "new_offer":
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("فروش یورو", callback_data="sell"),
                InlineKeyboardButton("خرید یورو", callback_data="buy")
            ]
        ])
        await query.message.reply_text("نوع آفر را انتخاب کنید:", reply_markup=keyboard)
        return OFFER_TYPE

    if data == "set_channel":
        await query.message.reply_text("آیدی کانال را وارد کنید:\n\nمثال: @mychannel")
        return SET_CHANNEL


async def offer_type_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["offer_type"] = query.data
    await query.message.reply_text("💶 مقدار یورو را وارد کنید:")
    return OFFER_AMOUNT


async def offer_amount_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        amount = float(update.message.text.replace(",", ""))
        if amount <= 0:
            raise ValueError
    except:
        await update.message.reply_text("❌ عدد معتبر وارد کنید.")
        return OFFER_AMOUNT
    context.user_data["amount"] = amount
    await update.message.reply_text("📍 شهر را وارد کنید:")
    return OFFER_CITY


async def offer_city_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["city"] = update.message.text.strip()
    await update.message.reply_text("💰 نرخ را وارد کنید:")
    return OFFER_RATE


async def offer_rate_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not AdminService.is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ دسترسی ندارید.")
        return ConversationHandler.END

    rate = update.message.text.strip()
    context.user_data["rate"] = rate

    offer_id = OfferService.create_offer(
        context.user_data["offer_type"],
        context.user_data["amount"],
        context.user_data["city"],
        rate
    )

    conn = get_db()
    row = conn.execute(
        "SELECT value FROM settings WHERE key='channel'").fetchone()
    conn.close()

    if row is None:
        await update.message.reply_text("❌ ابتدا کانال را تنظیم کنید.")
        return ConversationHandler.END

    offer = OfferService.get_offer(offer_id)

    msg = await context.bot.send_message(
        row["value"],
        build_offer_text(offer),
        reply_markup=active_offer_keyboard(offer_id)
    )

    conn = get_db()
    conn.execute(
        "UPDATE offers SET channel_message_id=?, channel_chat_id=? WHERE id=?",
        (msg.message_id, row["value"], offer_id)
    )
    conn.commit()
    conn.close()

    await update.message.reply_text(f"✅ آفر #{offer_id} در کانال منتشر شد.")
    return ConversationHandler.END


async def save_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    channel = update.message.text.strip()
    conn = get_db()
    conn.execute(
        "INSERT OR REPLACE INTO settings(key, value) VALUES('channel', ?)", (channel,))
    conn.commit()
    conn.close()
    await update.message.reply_text(f"✅ کانال ذخیره شد: {channel}")
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("عملیات لغو شد.")
    return ConversationHandler.END


create_offer_conv = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(admin_callback, pattern="^new_offer$"),
        CallbackQueryHandler(admin_callback, pattern="^set_channel$"),
    ],
    states={
        OFFER_TYPE: [CallbackQueryHandler(offer_type_handler, pattern="^(sell|buy)$")],
        OFFER_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, offer_amount_handler)],
        OFFER_CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, offer_city_handler)],
        OFFER_RATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, offer_rate_handler)],
        SET_CHANNEL: [MessageHandler(filters.TEXT & ~filters.COMMAND, save_channel)],
    },
    fallbacks=[CommandHandler("cancel", cancel)],
    per_message=False
)

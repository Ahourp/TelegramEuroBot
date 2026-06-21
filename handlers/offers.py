from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from telegram.ext import ContextTypes
from database import get_db


def build_offer_text(offer):
    if offer["status"] == "open":
        status_line = "🟢  باز  ·  در حال دریافت درخواست"
    else:
        status_line = "🔴  بسته  ·  فروخته شد"

    offer_type = "فروش یورو 💶" if offer["offer_type"] == "sell" else "خرید یورو 💷"

    return (
        f"╔{'═' * 34}╗\n"
        f"║{'🏦  آفر رسمی تبادل یورو  🏦':^34}║\n"
        f"╚{'═' * 34}╝\n"
        f"\n"
        f"  📌  نوع         {offer_type}\n"
        f"  💰  مقدار       {offer['amount']:,.0f} یورو\n"
        f"  📍  شهر         {offer['city']}\n"
        f"  📊  نرخ         {offer['rate']}\n"
        f"\n"
        f"{'─' * 36}\n"
        f"  {status_line}\n"
        f"  🆔  شماره آفر:  #{offer['id']}\n"
        f"{'─' * 36}"
    )


def build_request_flyer(offer, user, amount, city, request_id, payment_type="—"):
    offer_type = "فروش یورو" if offer["offer_type"] == "sell" else "خرید یورو"
    username = f"@{user.username}" if user.username else user.first_name

    return (
        f"┏{'━' * 34}┓\n"
        f"┃{'📥  درخواست جدید — مناقصه  📥':^34}┃\n"
        f"┗{'━' * 34}┛\n"
        f"\n"
        f"  🔗  آفر          #{offer['id']}  ({offer_type})\n"
        f"  👤  خریدار       {username}\n"
        f"  💵  مقدار        {amount:,.0f} یورو\n"
        f"  🏙️  شهر          {city}\n"
        f"  💳  پرداخت       {payment_type}\n"
        f"\n"
        f"{'┄' * 36}\n"
        f"  🎫  شماره درخواست   #{request_id}\n"
        f"  ⏳  وضعیت           در انتظار تأیید ادمین\n"
        f"{'┄' * 36}"
    )


def active_offer_keyboard(offer_id):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "✅  ثبت درخواست خرید",
            callback_data=f"offer_{offer_id}"
        )]
    ])


def closed_offer_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            "🔴  بسته شد — فروخته شد",
            callback_data="closed"
        )]
    ])


async def close_offer(offer_id):
    conn = get_db()
    conn.execute("UPDATE offers SET status='closed' WHERE id=?", (offer_id,))
    conn.commit()
    offer = conn.execute("SELECT * FROM offers WHERE id=?", (offer_id,)).fetchone()
    conn.close()
    return offer


async def update_channel_post(bot, offer):
    conn = get_db()
    row = conn.execute("SELECT value FROM settings WHERE key='channel'").fetchone()
    conn.close()
    if row is None:
        return
    try:
        await bot.edit_message_text(
            chat_id=row["value"],
            message_id=offer["channel_message_id"],
            text=build_offer_text(offer),
            reply_markup=closed_offer_keyboard()
        )
    except Exception as e:
        print("update_channel_post error:", e)


async def admin_close_offer(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    from services.admin_service import AdminService
    if not AdminService.is_admin(query.from_user.id):
        await query.answer("دسترسی ندارید.", show_alert=True)
        return
    await query.answer()
    offer_id = int(query.data.replace("close_", ""))
    offer = await close_offer(offer_id)
    await update_channel_post(context.bot, offer)
    await query.edit_message_text(f"🔴 آفر #{offer_id} بسته شد.")
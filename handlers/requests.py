from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)
from database import get_db
from handlers.offers import (
    build_request_flyer,
    close_offer,
    update_channel_post,
)

REQUEST_AMOUNT = 100
REQUEST_CITY = 101
REQUEST_PAYMENT = 102


async def offer_click_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    offer_id = int(query.data.split("_")[1])

    conn = get_db()
    offer = conn.execute(
        "SELECT * FROM offers WHERE id=?", (offer_id,)
    ).fetchone()
    conn.close()

    if not offer:
        await query.answer("آفر پیدا نشد.", show_alert=True)
        return ConversationHandler.END

    if offer["status"] != "open":
        await query.answer("این آفر دیگر فعال نیست.", show_alert=True)
        return ConversationHandler.END

    context.user_data.clear()
    context.user_data["offer_id"] = offer_id

    try:
        await context.bot.send_message(
            chat_id=query.from_user.id,
            text=(
                f"╔{'═' * 30}╗\n"
                f"║{'  ثبت درخواست خرید  ':^30}║\n"
                f"╚{'═' * 30}╝\n"
                f"\n"
                f"  🆔  آفر:     #{offer_id}\n"
                f"  💰  مقدار:   {offer['amount']:,.0f} یورو\n"
                f"  📊  نرخ:     {offer['rate']}\n"
                f"\n"
                f"{'═' * 32}\n"
                f"\n"
                f"  سوال  ۱  از  ۳\n"
                f"\n"
                f"  💶  چه مقدار یورو می‌خواهید؟\n"
                f"\n"
                f"  👉  عدد را وارد کنید\n"
                f"  مثال:  200\n"
            )
        )
        await query.answer("✅ ربات برای شما پیام فرستاد")
    except Exception:
        await query.answer(
            "ابتدا ربات را استارت کنید!",
            show_alert=True
        )
        return ConversationHandler.END

    return REQUEST_AMOUNT


async def request_amount_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if "offer_id" not in context.user_data:
        return ConversationHandler.END

    try:
        amount = float(update.message.text.replace(",", "").strip())
        if amount <= 0:
            raise ValueError
    except:
        await update.message.reply_text(
            "❌  عدد معتبر وارد کنید.\n"
            "مثال:  200"
        )
        return REQUEST_AMOUNT

    context.user_data["request_amount"] = amount

    await update.message.reply_text(
        f"{'═' * 32}\n"
        f"\n"
        f"  سوال  ۲  از  ۳\n"
        f"\n"
        f"  🏙️  در کدام شهر هستید؟\n"
        f"\n"
        f"  👉  نام شهر را وارد کنید\n"
        f"  مثال:  تهران\n"
    )
    return REQUEST_CITY


async def request_city_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if "offer_id" not in context.user_data:
        return ConversationHandler.END

    context.user_data["request_city"] = update.message.text.strip()

    # سوال سوم — نوع پرداخت با دکمه
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("💵  نقد", callback_data="payment_cash"),
            InlineKeyboardButton("🏦  حواله به حساب", callback_data="payment_transfer")
        ]
    ])

    await update.message.reply_text(
        f"{'═' * 32}\n"
        f"\n"
        f"  سوال  ۳  از  ۳\n"
        f"\n"
        f"  💳  نحوه پرداخت را انتخاب کنید:\n"
        f"\n",
        reply_markup=keyboard
    )
    return REQUEST_PAYMENT


async def request_payment_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    await query.answer()

    if "offer_id" not in context.user_data:
        return ConversationHandler.END

    payment_type = "نقد 💵" if query.data == "payment_cash" else "حواله به حساب 🏦"
    context.user_data["payment_type"] = payment_type

    offer_id = context.user_data["offer_id"]
    amount = context.user_data["request_amount"]
    city = context.user_data["request_city"]
    user = query.from_user

    conn = get_db()
    offer = conn.execute(
        "SELECT * FROM offers WHERE id=?", (offer_id,)
    ).fetchone()

    if not offer or offer["status"] != "open":
        conn.close()
        await query.edit_message_text("❌ این آفر دیگر فعال نیست.")
        context.user_data.clear()
        return ConversationHandler.END

    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO requests(offer_id, user_id, username, amount, city, status)
        VALUES(?, ?, ?, ?, ?, 'pending')
        """,
        (offer_id, user.id, user.username or user.first_name, amount, city)
    )
    request_id = cur.lastrowid
    conn.commit()

    channel_row = conn.execute(
        "SELECT value FROM settings WHERE key='channel'"
    ).fetchone()
    admins = conn.execute("SELECT telegram_id FROM admins").fetchall()
    conn.close()

    admin_keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅  تأیید", callback_data=f"accept_{request_id}"),
            InlineKeyboardButton("❌  رد", callback_data=f"reject_{request_id}")
        ]
    ])

    # فلایر با اطلاعات کامل شامل نوع پرداخت
    flyer = build_request_flyer(
        offer, user, amount, city, request_id, payment_type
    )

    if channel_row and offer["channel_message_id"]:
        try:
            await context.bot.send_message(
                chat_id=channel_row["value"],
                text=flyer,
                reply_to_message_id=offer["channel_message_id"],
                reply_markup=admin_keyboard
            )
        except Exception as e:
            print("channel error:", e)

    for admin in admins:
        try:
            await context.bot.send_message(
                admin["telegram_id"],
                flyer,
                reply_markup=admin_keyboard
            )
        except:
            pass

    await query.edit_message_text(
        f"╔{'═' * 30}╗\n"
        f"║{'  ✅  درخواست ثبت شد  ':^30}║\n"
        f"╚{'═' * 30}╝\n"
        f"\n"
        f"  💵  مقدار:    {amount:,.0f} یورو\n"
        f"  🏙️  شهر:      {city}\n"
        f"  💳  پرداخت:   {payment_type}\n"
        f"  🎫  شماره:    #{request_id}\n"
        f"\n"
        f"{'─' * 32}\n"
        f"  ⏳  منتظر تأیید ادمین باشید\n"
    )

    context.user_data.clear()
    return ConversationHandler.END


async def accept_request(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    from services.admin_service import AdminService
    if not AdminService.is_admin(query.from_user.id):
        await query.answer("⛔ فقط ادمین!", show_alert=True)
        return

    await query.answer()
    request_id = int(query.data.replace("accept_", ""))

    conn = get_db()
    request = conn.execute(
        "SELECT * FROM requests WHERE id=?", (request_id,)
    ).fetchone()

    if request is None:
        conn.close()
        return

    if request["status"] != "pending":
        conn.close()
        await query.answer("قبلاً بررسی شده.", show_alert=True)
        return

    conn.execute("UPDATE requests SET status='accepted' WHERE id=?", (request_id,))
    conn.execute(
        """
        UPDATE requests SET status='rejected'
        WHERE offer_id=? AND id<>? AND status='pending'
        """,
        (request["offer_id"], request_id)
    )
    conn.commit()
    conn.close()

    offer = await close_offer(request["offer_id"])
    await update_channel_post(context.bot, offer)

    try:
        await context.bot.send_message(
            request["user_id"],
            f"╔{'═' * 30}╗\n"
            f"║{'  🎉  درخواست تأیید شد!  ':^30}║\n"
            f"╚{'═' * 30}╝\n"
            f"\n"
            f"  💵  مقدار:  {request['amount']:,.0f} یورو\n"
            f"  🏙️  شهر:    {request['city']}\n"
            f"\n"
            f"{'─' * 32}\n"
            f"  📞  به زودی با شما تماس گرفته می‌شود\n"
        )
    except:
        pass

    await query.edit_message_text(
        query.message.text + "\n\n✅  تأیید شد."
    )


async def reject_request(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query
    from services.admin_service import AdminService
    if not AdminService.is_admin(query.from_user.id):
        await query.answer("⛔ فقط ادمین!", show_alert=True)
        return

    await query.answer()
    request_id = int(query.data.replace("reject_", ""))

    conn = get_db()
    request = conn.execute(
        "SELECT * FROM requests WHERE id=?", (request_id,)
    ).fetchone()

    if request is None:
        conn.close()
        return

    conn.execute("UPDATE requests SET status='rejected' WHERE id=?", (request_id,))
    conn.commit()
    conn.close()

    try:
        await context.bot.send_message(
            request["user_id"],
            f"╔{'═' * 30}╗\n"
            f"║{'  ❌  درخواست رد شد  ':^30}║\n"
            f"╚{'═' * 30}╝\n"
            f"\n"
            f"  آفر: #{request['offer_id']}\n"
            f"  می‌توانید برای آفرهای دیگر اقدام کنید.\n"
        )
    except:
        pass

    await query.edit_message_text(
        query.message.text + "\n\n❌  رد شد."
    )


request_conv = ConversationHandler(
    entry_points=[
        CallbackQueryHandler(
            offer_click_handler,
            pattern=r"^offer_\d+$"
        )
    ],
    states={
        REQUEST_AMOUNT: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                request_amount_handler
            )
        ],
        REQUEST_CITY: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                request_city_handler
            )
        ],
        REQUEST_PAYMENT: [
            CallbackQueryHandler(
                request_payment_handler,
                pattern=r"^payment_(cash|transfer)$"
            )
        ]
    },
    fallbacks=[],
    per_user=True,
    per_chat=False,
    per_message=False,
    allow_reentry=True
)
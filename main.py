from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler
)
from config import BOT_TOKEN
from models import init_db
from handlers.admin import start_admin, create_offer_conv
from handlers.requests import (
    request_conv,
    accept_request,
    reject_request
)
from handlers.offers import admin_close_offer


def main():
    init_db()

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

    # دستور start
    app.add_handler(CommandHandler("start", start_admin))

    # مکالمه ادمین — باید قبل از request_conv باشد
    app.add_handler(create_offer_conv)

    # مکالمه مشتری — شامل کلیک روی دکمه آفر + دو سوال + ارسال فلایر
    # این handler باید قبل از CallbackQueryHandler های جداگانه باشد
    app.add_handler(request_conv)

    # تأیید درخواست توسط ادمین
    app.add_handler(
        CallbackQueryHandler(accept_request, pattern=r"^accept_\d+$")
    )

    # رد درخواست توسط ادمین
    app.add_handler(
        CallbackQueryHandler(reject_request, pattern=r"^reject_\d+$")
    )

    # بستن آفر توسط ادمین
    app.add_handler(
        CallbackQueryHandler(admin_close_offer, pattern=r"^close_\d+$")
    )

    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

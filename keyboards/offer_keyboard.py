from telegram import (
    InlineKeyboardMarkup,
    InlineKeyboardButton
)


def active_offer_keyboard(
    offer_id: int
):

    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="✅ ثبت درخواست",
                    callback_data=f"offer_{offer_id}"
                )
            ]
        ]
    )


def closed_offer_keyboard():

    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="🔴 بسته شده",
                    callback_data="closed"
                )
            ]
        ]
    )


def admin_offer_keyboard(
    offer_id: int
):

    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="🔒 بستن آفر",
                    callback_data=f"close_{offer_id}"
                )
            ]
        ]
    )


def admin_request_keyboard(
    request_id: int
):

    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    text="✅ تأیید",
                    callback_data=f"accept_{request_id}"
                ),
                InlineKeyboardButton(
                    text="❌ رد",
                    callback_data=f"reject_{request_id}"
                )
            ]
        ]
    )
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("➕ آفر جدید", callback_data="new_offer")],
        [InlineKeyboardButton("📢 تنظیم کانال", callback_data="set_channel")],
        [InlineKeyboardButton("📊 آفرهای فعال", callback_data="offers")],
    ])

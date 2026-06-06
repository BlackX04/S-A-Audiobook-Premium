import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot Token
TOKEN = "8665859304:AAFJSD-FpR6Qw_oFSPBl99KqzDKghJfFU_Q"

# Membership Plans
MEMBERSHIP_PLANS = {
    "1_month": {"price": "₹199", "duration": "1 mahina"},
    "lifetime": {"price": "₹349", "duration": "Life Time"},
}

# QR Code Image Path
QR_CODE_PATH = "qr_code.jpg"

# Premium Group Link
PREMIUM_GROUP_LINK = "https://t.me/+6WSTchIgHJZhZWRl"

async def start(update: Update, context) -> None:
    """Sends a welcome message and options to the user."""
    user = update.effective_user
    await update.message.reply_html(
        f"Hi {user.mention_html()}!\n\n"
        "Welcome to S A Audiobook Premium.\n"
        "Here you can subscribe to our exclusive audiobook content."
    )
    await show_plans(update, context)

async def show_plans(update: Update, context) -> None:
    """Displays membership plans to the user."""
    price_1_month = MEMBERSHIP_PLANS["1_month"]["price"]
    price_lifetime = MEMBERSHIP_PLANS["lifetime"]["price"]
    keyboard = [
        [InlineKeyboardButton(f"1 Mahina - {price_1_month}", callback_data="plan_1_month")],
        [InlineKeyboardButton(f"Life Time - {price_lifetime}", callback_data="plan_lifetime")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.effective_message.reply_text(
        "Please choose a membership plan:", reply_markup=reply_markup
    )

async def button(update: Update, context) -> None:
    """Parses the CallbackQuery and updates the message text."""
    query = update.callback_query
    await query.answer()

    plan_key = query.data.replace("plan_", "")
    if plan_key in MEMBERSHIP_PLANS:
        plan = MEMBERSHIP_PLANS[plan_key]
        duration = plan["duration"]
        price = plan["price"]
        message_text = (
            f"You have selected the {duration} plan for {price}.\n\n"
            "To complete your payment, please scan the QR code below using any UPI app."
        )
        await query.edit_message_text(text=message_text)
        with open(QR_CODE_PATH, "rb") as photo_file:
            await context.bot.send_photo(
                chat_id=query.message.chat_id,
                photo=photo_file,
                caption="UPI ID: singh7631@ptyes"
            )
        await query.message.reply_text(
            "Payment karne ke baad, apne transaction ka screenshot yahan bhejein.\n"
            "Hum aapka plan jaldi activate kar denge."
        )
    else:
        await query.edit_message_text(text="Invalid plan selected. Please try again.")
        await show_plans(update, context)

async def handle_photo(update: Update, context) -> None:
    """Handles incoming photo messages (payment screenshots)."""
    user = update.effective_user
    await update.message.reply_text(
        f"Thank you {user.first_name}!\n\n"
        "Aapka payment screenshot mil gaya hai.\n\n"
        "Ab niche diye gaye link par click karke premium group mein join request bhejein:\n\n"
        f"{PREMIUM_GROUP_LINK}\n\n"
        "Hum aapki payment verify karke request approve kar denge."
    )

async def help_command(update: Update, context) -> None:
    """Sends a message when the command /help is issued."""
    await update.message.reply_text(
        "Commands:\n"
        "/start - Membership plans dekhein\n"
        "/help - Help message\n\n"
        "Payment ke baad screenshot bhejein aur premium group join karein."
    )

async def echo(update: Update, context) -> None:
    """Echo the user message if it's not a photo."""
    await update.message.reply_text(
        "Membership lene ke liye /start command bhejein.\n"
        "Payment ke baad screenshot yahan bhejein."
    )

def main() -> None:
    """Start the bot."""
    application = Application.builder().token(TOKEN).build()

    # Command handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    # Handle photo messages (payment screenshots)
    application.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, handle_photo))

    # Handle text messages
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    # Handle callback queries (button clicks)
    application.add_handler(CallbackQueryHandler(button))

    # Run the bot
    print("Bot is running... Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import qrcode
import io

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Bot token (replace with your actual token if needed)
TOKEN = '7988315473:AAGhIEDrLzA8yWM4UZHp-Cf9rWuCpQiurig'

# Pricelist (example, modify as needed)
PRICELIST = {
    'ccc.app': 100,  # Price in INR
    'ddd.app': 200,
    'eee.app': 150,
    'fff.app': 250,
}

# UPI ID for payment
UPI_ID = '9340696963@fam'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command or 'hi' message."""
    user_message = update.message.text.lower()
    if user_message in ['hi', '/start']:
        # Create inline keyboard with app buttons
        keyboard = []
        for app in PRICELIST.keys():
            keyboard.append([InlineKeyboardButton(app, callback_data=app)])
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "Hi! Here is the list of apps with pricing. Click on an app to generate a payment QR code:",
            reply_markup=reply_markup
        )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle button clicks."""
    query = update.callback_query
    await query.answer()
    
    app_name = query.data
    if app_name in PRICELIST:
        price = PRICELIST[app_name]
        # Generate UPI payment URL
        upi_url = f"upi://pay?pa={UPI_ID}&pn={app_name}&am={price}&cu=INR"
        
        # Generate QR code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(upi_url)
        qr.make(fit=True)
        img = qr.make_image(fill='black', back_color='white')
        
        # Save QR to bytes
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        # Send QR code as photo
        await query.message.reply_photo(
            photo=buffer,
            caption=f"Scan this QR code to pay {price} INR for {app_name} via UPI."
        )
    else:
        await query.message.reply_text("Invalid app selected.")

def main() -> None:
    """Start the bot."""
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # Also handle 'hi' as a message
    from telegram.ext import MessageHandler, filters
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, start))
    
    # Run the bot
    application.run_polling()

if __name__ == '__main__':
    main()

import os
from datetime import datetime, timedelta
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, ConversationHandler, filters, ContextTypes
from database import FinanceDatabase

# Conversation states for adding records
DATETIME, DESCRIPTION, TYPE, CATEGORY, AMOUNT = range(5)

# Conversation states for adding category
ADD_CATEGORY_TYPE, ADD_CATEGORY_NAME = range(5, 7)

# Initialize database
db = FinanceDatabase()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command - welcome message"""
    welcome_text = (
        "💰 Welcome to Finance Recorder Bot!\n\n"
        "📝 Recording Commands:\n"
        "/add - Add a new financial record\n"
        "/summary - View your financial summary\n"
        "/records - View recent records\n\n"
        "⚙️ Category Management:\n"
        "/addcategory - Add new income/expense category\n"
        "/categories - View all categories\n\n"
        "/cancel - Cancel current operation\n\n"
        "Let's track your finances!"
    )
    await update.message.reply_text(welcome_text)


async def add_record_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start the add record conversation"""
    await update.message.reply_text(
        "Let's add a new record!\n\n"
        "Please enter the date and time (or type 'now' for current time):\n"
        "Format: YYYY-MM-DD HH:MM or 'now'"
    )
    return DATETIME


async def get_datetime(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get datetime from user"""
    user_input = update.message.text.strip()

    if user_input.lower() == 'now':
        context.user_data['datetime'] = datetime.now().strftime('%Y-%m-%d %H:%M')
    else:
        try:
            # Validate datetime format
            datetime.strptime(user_input, '%Y-%m-%d %H:%M')
            context.user_data['datetime'] = user_input
        except ValueError:
            await update.message.reply_text(
                "Invalid format! Please use YYYY-MM-DD HH:MM or type 'now'\n"
                "Example: 2025-10-23 14:30"
            )
            return DATETIME

    await update.message.reply_text(
        f"✅ Date/Time: {context.user_data['datetime']}\n\n"
        "Now enter a description for this record:"
    )
    return DESCRIPTION


async def get_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get description from user"""
    context.user_data['description'] = update.message.text.strip()

    keyboard = [['income', 'expense']]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)

    await update.message.reply_text(
        f"✅ Description: {context.user_data['description']}\n\n"
        "Select the type:",
        reply_markup=reply_markup
    )
    return TYPE


async def get_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get type from user and show categories"""
    record_type = update.message.text.strip().lower()

    if record_type not in ['income', 'expense']:
        keyboard = [['income', 'expense']]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        await update.message.reply_text(
            "Please select either 'income' or 'expense':",
            reply_markup=reply_markup
        )
        return TYPE

    context.user_data['type'] = record_type

    # Get categories for this type
    categories = db.get_category_names(record_type)

    if not categories:
        await update.message.reply_text(
            f"No categories found for {record_type}!\n"
            f"Please use /addcategory to add a category first, then try again.",
            reply_markup=ReplyKeyboardRemove()
        )
        context.user_data.clear()
        return ConversationHandler.END

    # Create keyboard with categories (3 per row)
    keyboard = []
    for i in range(0, len(categories), 3):
        keyboard.append(categories[i:i+3])

    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)

    await update.message.reply_text(
        f"✅ Type: {record_type}\n\n"
        f"Select a category for this {record_type}:",
        reply_markup=reply_markup
    )
    return CATEGORY


async def get_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get category from user"""
    category = update.message.text.strip()
    record_type = context.user_data['type']

    # Verify category exists
    valid_categories = db.get_category_names(record_type)

    if category not in valid_categories:
        keyboard = []
        for i in range(0, len(valid_categories), 3):
            keyboard.append(valid_categories[i:i+3])
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)

        await update.message.reply_text(
            f"Invalid category! Please select from the list:",
            reply_markup=reply_markup
        )
        return CATEGORY

    context.user_data['category'] = category

    await update.message.reply_text(
        f"✅ Category: {category}\n\n"
        "Enter the amount (numbers only):",
        reply_markup=ReplyKeyboardRemove()
    )
    return AMOUNT


async def get_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get amount and save record"""
    try:
        amount = float(update.message.text.strip())

        if amount <= 0:
            await update.message.reply_text(
                "Amount must be greater than 0. Please enter a valid amount:"
            )
            return AMOUNT

        context.user_data['amount'] = amount

        # Save to database
        record_id = db.add_record(
            datetime_str=context.user_data['datetime'],
            description=context.user_data['description'],
            record_type=context.user_data['type'],
            category=context.user_data['category'],
            amount=amount
        )

        # Show summary
        summary = (
            f"✅ Record saved successfully!\n\n"
            f"🆔 ID: {record_id}\n"
            f"📅 Date/Time: {context.user_data['datetime']}\n"
            f"📝 Description: {context.user_data['description']}\n"
            f"📊 Type: {context.user_data['type'].upper()}\n"
            f"🏷️ Category: {context.user_data['category']}\n"
            f"💵 Amount: LKR {amount:,.2f}\n\n"
            f"Use /add to add another record or /summary to view your summary."
        )

        await update.message.reply_text(summary)

        # Clear user data
        context.user_data.clear()

        return ConversationHandler.END

    except ValueError:
        await update.message.reply_text(
            "Invalid amount! Please enter a valid number:"
        )
        return AMOUNT


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel the conversation"""
    context.user_data.clear()
    await update.message.reply_text(
        "❌ Operation cancelled. Use /add to start again.",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END


async def view_summary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show financial summary"""
    # Overall summary
    overall = db.get_summary()

    # Calculate date ranges
    now = datetime.now()
    week_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = (week_start - timedelta(days=week_start.weekday())).strftime('%Y-%m-%d %H:%M')

    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0).strftime('%Y-%m-%d %H:%M')
    now_str = now.strftime('%Y-%m-%d %H:%M')

    week_summary = db.get_summary(week_start, now_str)
    month_summary = db.get_summary(month_start, now_str)

    summary_text = (
        f"💰 FINANCIAL SUMMARY\n"
        f"{'='*30}\n\n"
        f"📊 ALL TIME:\n"
        f"💚 Income: LKR {overall['income']:,.2f} ({overall['income_count']} records)\n"
        f"❤️ Expenses: LKR {overall['expense']:,.2f} ({overall['expense_count']} records)\n"
        f"💙 Balance: LKR {overall['balance']:,.2f}\n\n"
        f"📅 THIS MONTH:\n"
        f"💚 Income: LKR {month_summary['income']:,.2f}\n"
        f"❤️ Expenses: LKR {month_summary['expense']:,.2f}\n"
        f"💙 Balance: LKR {month_summary['balance']:,.2f}\n\n"
        f"📆 THIS WEEK:\n"
        f"💚 Income: LKR {week_summary['income']:,.2f}\n"
        f"❤️ Expenses: LKR {week_summary['expense']:,.2f}\n"
        f"💙 Balance: LKR {week_summary['balance']:,.2f}\n"
    )

    await update.message.reply_text(summary_text)


async def view_records(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show recent records"""
    records = db.get_all_records()

    if not records:
        await update.message.reply_text("No records found. Use /add to add your first record!")
        return

    # Show last 10 records
    records_text = "📋 RECENT RECORDS (Last 10)\n" + "="*30 + "\n\n"

    for record in records[:10]:
        icon = "💚" if record['type'] == 'income' else "❤️"
        records_text += (
            f"{icon} #{record['id']} - {record['datetime']}\n"
            f"📝 {record['description']}\n"
            f"📊 Type: {record['type'].upper()}\n"
            f"🏷️ Category: {record['category']}\n"
            f"💵 Amount: LKR {record['amount']:,.2f}\n"
            f"{'-'*30}\n"
        )

    await update.message.reply_text(records_text)


# Category management commands
async def add_category_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start adding a new category"""
    keyboard = [['income', 'expense']]
    reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)

    await update.message.reply_text(
        "🏷️ Let's add a new category!\n\n"
        "Select the type (income or expense):",
        reply_markup=reply_markup
    )
    return ADD_CATEGORY_TYPE


async def get_new_category_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get the type for new category"""
    category_type = update.message.text.strip().lower()

    if category_type not in ['income', 'expense']:
        keyboard = [['income', 'expense']]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        await update.message.reply_text(
            "Please select either 'income' or 'expense':",
            reply_markup=reply_markup
        )
        return ADD_CATEGORY_TYPE

    context.user_data['new_category_type'] = category_type

    # Show existing categories
    existing = db.get_category_names(category_type)
    existing_text = "\n".join([f"• {cat}" for cat in existing])

    await update.message.reply_text(
        f"✅ Type: {category_type}\n\n"
        f"Existing {category_type} categories:\n{existing_text}\n\n"
        f"Enter the name for the new category:",
        reply_markup=ReplyKeyboardRemove()
    )
    return ADD_CATEGORY_NAME


async def get_new_category_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Get the name for new category and save it"""
    category_name = update.message.text.strip()
    category_type = context.user_data['new_category_type']

    if not category_name:
        await update.message.reply_text("Category name cannot be empty. Please enter a name:")
        return ADD_CATEGORY_NAME

    # Try to add the category
    success = db.add_category(category_name, category_type)

    if success:
        await update.message.reply_text(
            f"✅ Category '{category_name}' added successfully to {category_type} categories!\n\n"
            f"You can now use it when adding records with /add"
        )
    else:
        await update.message.reply_text(
            f"❌ Category '{category_name}' already exists!\n"
            f"Please use a different name or use /categories to view existing ones."
        )

    context.user_data.clear()
    return ConversationHandler.END


async def view_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show all categories"""
    income_categories = db.get_categories('income')
    expense_categories = db.get_categories('expense')

    categories_text = "🏷️ CATEGORIES\n" + "="*30 + "\n\n"

    categories_text += "💚 INCOME CATEGORIES:\n"
    if income_categories:
        for cat in income_categories:
            categories_text += f"• {cat['name']}\n"
    else:
        categories_text += "  No income categories yet\n"

    categories_text += "\n❤️ EXPENSE CATEGORIES:\n"
    if expense_categories:
        for cat in expense_categories:
            categories_text += f"• {cat['name']}\n"
    else:
        categories_text += "  No expense categories yet\n"

    categories_text += "\n💡 Use /addcategory to add new categories"

    await update.message.reply_text(categories_text)


def main():
    """Run the bot"""
    # Get token from environment variable
    token = os.getenv('TELEGRAM_BOT_TOKEN')

    if not token:
        print("ERROR: TELEGRAM_BOT_TOKEN not found in environment variables!")
        print("Please create a .env file with your bot token.")
        print("Get your token from @BotFather on Telegram")
        return

    # Create application
    application = Application.builder().token(token).build()

    # Add conversation handler for adding records
    add_record_handler = ConversationHandler(
        entry_points=[CommandHandler('add', add_record_start)],
        states={
            DATETIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_datetime)],
            DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_description)],
            TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_type)],
            CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_category)],
            AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_amount)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )

    # Add conversation handler for adding categories
    add_category_handler = ConversationHandler(
        entry_points=[CommandHandler('addcategory', add_category_start)],
        states={
            ADD_CATEGORY_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_new_category_type)],
            ADD_CATEGORY_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_new_category_name)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )

    # Add handlers
    application.add_handler(CommandHandler('start', start))
    application.add_handler(add_record_handler)
    application.add_handler(add_category_handler)
    application.add_handler(CommandHandler('summary', view_summary))
    application.add_handler(CommandHandler('records', view_records))
    application.add_handler(CommandHandler('categories', view_categories))

    # Start the bot
    # Check if we should use webhook (for cloud deployment) or polling (for local)
    webhook_url = os.getenv('RENDER_EXTERNAL_URL')

    if webhook_url:
        # Webhook mode for cloud deployment (Render)
        port = int(os.getenv('PORT', 8443))
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')

        print(f"Bot is running in webhook mode on port {port}...")
        application.run_webhook(
            listen='0.0.0.0',
            port=port,
            url_path=bot_token,
            webhook_url=f"{webhook_url}/{bot_token}"
        )
    else:
        # Polling mode for local development
        print("Bot is running in polling mode... Press Ctrl+C to stop")
        application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()

    main()

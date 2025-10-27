# Finance Recorder Bot

A free, simple financial tracking system with a Telegram chatbot for data entry and a web dashboard for visualization. Track your income and expenses, view summaries by time period, and export to Excel.

## Features

- **Telegram Bot Interface**: Easy data entry through chat
- **SQLite Database**: Local, free database storage
- **Web Dashboard**: Beautiful interface to view your finances
- **Summary Statistics**: View income/expenses by week, month, and all-time
- **Excel Export**: Export all records to formatted Excel file
- **Real-time Charts**: Visual representation of your finances
- **100% Free**: No hosting costs, runs locally

## Tech Stack

- **Python 3.8+**: Backend language
- **Telegram Bot API**: Chat interface
- **Flask**: Web framework
- **SQLite**: Database
- **Chart.js**: Charts and visualization
- **OpenPyXL**: Excel file generation

## Installation

### 1. Prerequisites

- Python 3.8 or higher
- Telegram account
- pip (Python package manager)

### 2. Clone or Download

Download this project to your computer.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Telegram Bot

1. Open Telegram and search for `@BotFather`
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token you receive
5. Create a `.env` file in the project directory:

```bash
cp .env.example .env
```

6. Edit `.env` and add your token:

```
TELEGRAM_BOT_TOKEN=your_actual_token_here
```

## Usage

### Running the Telegram Bot

Start the bot to enable data entry via Telegram:

```bash
python telegram_bot.py
```

The bot will start running. Keep this terminal open.

### Using the Telegram Bot

1. Find your bot on Telegram (search for the username you created)
2. Start a chat and send `/start`
3. Use these commands:
   - `/add` - Add a new financial record
   - `/summary` - View financial summary
   - `/records` - View recent records
   - `/cancel` - Cancel current operation

### Adding a Record

1. Send `/add` to the bot
2. Enter date/time (or type 'now' for current time)
   - Format: `YYYY-MM-DD HH:MM`
   - Example: `2025-10-23 14:30`
3. Enter a description
   - Example: `Coffee at Starbucks`
4. Select type: `income` or `expense`
5. Enter amount (numbers only)
   - Example: `5.50`

### Running the Web Dashboard

In a **new terminal window** (keep the bot running), start the dashboard:

```bash
python web_dashboard.py
```

Open your browser and go to: `http://localhost:5000`

## Dashboard Features

### Summary Cards
- **All Time**: Total income, expenses, and balance
- **This Month**: Current month statistics
- **This Week**: Current week statistics

### Charts
- Visual comparison of income vs expenses
- Interactive bar charts

### Records Table
- View all your financial records
- Filter by:
  - All Time
  - This Month
  - This Week
- Color-coded by type (green for income, red for expenses)

### Excel Export
- Click "Export to Excel" button
- Downloads a formatted Excel file with:
  - All records in a detailed table
  - Summary sheet with totals
  - Color-coded amounts
  - Professional formatting

## Project Structure

```
Finace Recorder Bot/
├── database.py           # Database management
├── telegram_bot.py       # Telegram bot interface
├── web_dashboard.py      # Flask web application
├── templates/
│   └── dashboard.html    # Dashboard UI
├── requirements.txt      # Python dependencies
├── .env                  # Your bot token (create this)
├── .env.example          # Example environment file
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## Database Schema

### Records Table

| Column      | Type    | Description                    |
|-------------|---------|--------------------------------|
| id          | INTEGER | Primary key (auto-increment)   |
| datetime    | TEXT    | Date and time of transaction   |
| description | TEXT    | Description of transaction     |
| type        | TEXT    | 'income' or 'expense'          |
| amount      | REAL    | Amount of transaction          |
| created_at  | TEXT    | Record creation timestamp      |

## API Endpoints

The web dashboard exposes these API endpoints:

- `GET /` - Main dashboard page
- `GET /api/summary` - Get financial summary (all time, month, week)
- `GET /api/records` - Get all records
- `GET /api/records/<period>` - Get records by period (week/month)
- `GET /api/export/excel` - Download Excel file

## Troubleshooting

### Bot doesn't respond
- Make sure `telegram_bot.py` is running
- Check your bot token in `.env` file
- Verify the token with @BotFather

### Dashboard shows no data
- Make sure you've added records via the Telegram bot first
- Check that `finance_records.db` file exists
- Refresh the browser page

### Can't install dependencies
```bash
# Try upgrading pip first
python -m pip install --upgrade pip

# Then install requirements again
pip install -r requirements.txt
```

### Port 5000 already in use
Edit `web_dashboard.py` and change the port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change to 5001 or any available port
```

## Security Notes

- The `.env` file contains your bot token - never share it
- `.env` is in `.gitignore` to prevent accidental commits
- This bot is designed for personal use only
- Database is stored locally (not encrypted)

## Customization

### Change Currency Symbol
Edit `templates/dashboard.html` and `web_dashboard.py` to replace `$` with your currency.

### Add More Fields
Modify `database.py` to add columns like:
- Category (food, transport, entertainment, etc.)
- Payment method
- Notes

### Change Colors
Edit the CSS in `templates/dashboard.html`:
```css
.income { color: #00B050; }  /* Change income color */
.expense { color: #FF0000; } /* Change expense color */
```

## Future Enhancements

Potential features to add:
- Categories for records
- Budget tracking
- Recurring transactions
- Multiple users
- Data backup
- Cloud sync
- Mobile app
- Receipt photo upload

## License

Free to use and modify for personal use.

## Support

If you encounter issues:
1. Check the Troubleshooting section
2. Review your `.env` file
3. Ensure all dependencies are installed
4. Check that both bot and dashboard are running

---

## Quick Start Guide

If you're new to this project or updating from an older version, follow these steps:

### 1. Delete old database (if exists)

If you have an existing database from a previous version without category support:

```bash
rm finance_records.db
```

### 2. Start the bot

```bash
python telegram_bot.py
```

Keep this terminal window open while using the bot.

### 3. Start the dashboard (in another terminal)

Open a new terminal window and run:

```bash
python web_dashboard.py
```

The dashboard will be available at `http://localhost:5000`

### 4. Try the new features

**Via Telegram Bot:**
- Add a record via Telegram using `/add` and see category selection
- Use `/addcategory` to create a new category (income or expense)
- Use `/categories` to view all your categories
- Use `/summary` to see your financial overview
- Use `/records` to view recent transactions

**Via Web Dashboard:**
- Open `http://localhost:5000` in your browser
- Try the **custom date filter** at the top (select From and To dates, then click Apply Filter)
- Click **"Manage Categories"** button to:
  - Add new income or expense categories
  - Delete existing categories
  - View all categories organized by type
- Use the **tabs** to filter records by All Time, This Month, This Week, or Custom Range
- Click **"Export to Excel"** to download a formatted spreadsheet with category breakdown

---

**Made with Python** - A free, simple finance tracker for personal use.

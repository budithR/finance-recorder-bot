# New Charts and Demo Data Guide

## New Features Added

### 1. Demo Data Generator

**Purpose:** Generate realistic demo data to test the new charts and features.

**Location:** Top control bar in the dashboard

**Buttons:**
- **🎲 Generate Demo Data** (Orange button) - Creates 12 months of sample financial records
- **🗑️ Clear All Data** (Red button) - Removes all financial records (categories are preserved)

**How it works:**
- Generates 15-25 random records per month
- Goes back 12 months from current date
- Uses your existing categories
- Creates realistic amounts:
  - Income: $100-$3000
  - Expenses: $5-$500
- 60% expenses, 40% income distribution

**Usage:**
1. Click "Generate Demo Data" button
2. Confirm the action
3. Page will reload with sample data
4. You can now see meaningful charts

**Note:** Demo data can only be generated if database is empty. Use "Clear All Data" first if you have existing records.

---

### 2. Monthly Overview Chart

**Purpose:** Visualize income and expenses for each month of a selected year.

**Location:** Below the main summary chart

**Features:**
- **Year Selector**: Choose any year from the past 6 years
- **Data Type Filter**:
  - **Both** - Shows both income and expenses (default)
  - **Income Only** - Shows only income data
  - **Expenses Only** - Shows only expense data

**Chart Details:**
- Bar chart showing all 12 months (Jan-Dec)
- Green bars for income
- Red bars for expenses
- Y-axis shows dollar amounts
- Automatically updates when filters change

**Usage:**
1. Select a year from the dropdown
2. Choose what data to display (Both/Income/Expenses)
3. Chart updates automatically

---

### 3. Weekly Overview Chart

**Purpose:** Visualize income and expenses for each week of a selected month.

**Location:** Below the monthly chart

**Features:**
- **Year Selector**: Choose any year from the past 6 years
- **Month Selector**: Choose any month (January-December)
- **Data Type Filter**:
  - **Both** - Shows both income and expenses (default)
  - **Income Only** - Shows only income data
  - **Expenses Only** - Shows only expense data

**Chart Details:**
- Bar chart showing all weeks in the selected month
- Weeks are calculated Sunday-Sunday
- Green bars for income
- Red bars for expenses
- Y-axis shows dollar amounts
- Automatically updates when filters change

**Usage:**
1. Select a year from the dropdown
2. Select a month from the dropdown
3. Choose what data to display (Both/Income/Expenses)
4. Chart updates automatically

---

## Step-by-Step Testing Guide

### For New Users (No Data):

1. **Start the dashboard:**
   ```bash
   python web_dashboard.py
   ```

2. **Open browser** at `http://localhost:5000`

3. **Generate demo data:**
   - Click the orange "🎲 Generate Demo Data" button
   - Confirm the action
   - Wait for page to reload

4. **Explore the charts:**
   - **Monthly Chart**: Change the year to see different years
   - **Monthly Chart**: Try filtering by Income Only or Expenses Only
   - **Weekly Chart**: Select different months to see weekly breakdown
   - **Weekly Chart**: Try the data type filters

5. **Test with real data:**
   - Click "Clear All Data" to remove demo data
   - Use Telegram bot to add real records
   - Charts will update with your actual data

### For Existing Users (Have Data):

1. Your existing data will automatically appear in the new charts
2. Select different years and months to analyze your spending patterns
3. Use the data type filters to focus on income or expenses
4. Charts update automatically every 30 seconds

---

## API Endpoints

### Demo Data:
- `POST /api/demo/generate` - Generate demo data
- `POST /api/demo/clear` - Clear all records

### Chart Data:
- `GET /api/charts/monthly?year=YYYY` - Get monthly data for a year
- `GET /api/charts/weekly?year=YYYY&month=MM` - Get weekly data for a month

---

## Database Methods

### New Methods in `database.py`:

- `get_monthly_data(year)` - Returns income/expense for each month
- `get_weekly_data(year, month)` - Returns income/expense for each week
- `generate_demo_data()` - Generates 12 months of sample data
- `clear_all_records()` - Clears all financial records

---

## Tips

1. **Best Practice**: Use demo data first to understand how charts work
2. **Data Requirements**: Charts need at least a few records to be meaningful
3. **Year Range**: Year dropdowns show current year and 5 years back
4. **Auto-Refresh**: All charts refresh every 30 seconds automatically
5. **Mobile Friendly**: Charts are responsive and work on mobile devices

---

## Troubleshooting

**Q: I don't see any data in the charts**
- Make sure you have records in your database
- Try generating demo data first
- Check that the selected year/month has records

**Q: Demo data button doesn't work**
- You might already have records. Use "Clear All Data" first
- Check the browser console for error messages
- Ensure the dashboard backend is running

**Q: Charts show $0.00 for all months/weeks**
- Select a year/month that has data
- Generate demo data to populate all months

**Q: Can I delete the demo data?**
- Yes! Click "Clear All Data" button
- This removes all records but keeps your categories

---

## Examples

### Monthly Chart Examples:

**View Both (Default):**
- Green and red bars side by side
- Easy comparison of income vs expenses per month

**Income Only:**
- Only green bars showing
- See income trends across the year
- Identify high/low income months

**Expenses Only:**
- Only red bars showing
- Spot spending patterns
- Find months with high expenses

### Weekly Chart Examples:

**Use Cases:**
- Track weekly budgets
- Compare weeks within a month
- Identify spending spikes
- Monitor weekly income patterns

---

## Future Enhancements

Potential improvements:
- Pie charts for category breakdown
- Line charts for trend analysis
- Export charts as images
- Compare multiple years
- Budget vs actual comparison
- Forecast predictions

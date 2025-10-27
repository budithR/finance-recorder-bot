# Changes Summary

## New Features Implemented

### 1. Category System

**Income Categories (Default):**
- Salary
- Business-income
- Debit-income

**Expense Categories (Default):**
- Entertainment
- Healthcare
- Transportation
- Bills
- Cloths
- Subscriptions
- Fuel
- Business
- Debit-expense

### 2. Telegram Bot Updates

**New Commands:**
- `/addcategory` - Add new income or expense category via Telegram
- `/categories` - View all categories

**Updated Flow:**
When adding a record with `/add`, the bot now asks:
1. Date/Time
2. Description
3. Type (income/expense)
4. **Category** (dynamically shown based on type selected)
5. Amount

### 3. Web Dashboard Updates

**New Features:**
- **Custom Date Filter**: Select any date range with "From" and "To" date pickers
  - Apply Filter button to view data for custom range
  - Clear Filter button to reset
  - Custom range card appears in summary when active

- **Category Management Modal**: Click "Manage Categories" button to:
  - View all income and expense categories
  - Add new categories (select type and enter name)
  - Delete existing categories

- **Enhanced Records Table**: Now displays the category column

**Updated Tabs:**
- All Time
- This Month
- This Week
- **Custom Range** (appears only when custom filter is applied)

### 4. Excel Export Enhancement

**New Sheets:**
- Financial Records (now includes Category column)
- Summary (unchanged)
- **By Category** (NEW) - Breakdown showing totals by category for both income and expenses

### 5. Database Schema

**New Table: categories**
- id (Primary Key)
- name (Unique)
- type (income/expense)
- created_at

**Updated Table: records**
- Added `category` column

## How to Use

### Adding Records via Telegram

1. Send `/add` to the bot
2. Enter date/time (or 'now')
3. Enter description
4. Select type (income/expense)
5. **Select category from the list shown**
6. Enter amount

### Managing Categories

**Via Telegram:**
- Send `/addcategory`
- Select type (income/expense)
- Enter category name
- View all categories with `/categories`

**Via Web Dashboard:**
- Click "Manage Categories" button
- Select type (income/expense)
- Enter category name
- Click "Add Category"
- Delete categories using the Delete button next to each

### Using Custom Date Filter

**On Web Dashboard:**
1. Select start date in "From" field
2. Select end date in "To" field
3. Click "Apply Filter"
4. View summary card and records for that period
5. Click "Clear Filter" to reset

## Technical Details

### API Endpoints Added

- `GET /api/categories` - Get all categories
- `GET /api/categories/<type>` - Get categories by type
- `POST /api/categories/add` - Add new category
- `DELETE /api/categories/delete/<id>` - Delete category
- `GET /api/records/custom?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` - Get records by custom date range
- `GET /api/summary/by-category` - Get summary grouped by category
- `GET /api/summary?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` - Get summary with custom range

### Database Methods Added

- `get_categories(category_type)` - Get categories by type
- `add_category(name, category_type)` - Add new category
- `delete_category(category_id)` - Delete category
- `get_category_names(category_type)` - Get list of category names
- `get_summary_by_category(start_date, end_date)` - Get breakdown by category

## Migration Note

If you had an existing database, you'll need to delete the old `finance_records.db` file to create the new schema with categories support. The new categories will be automatically created on first run.

Alternatively, you can manually migrate by:
1. Backing up your data
2. Deleting the old database
3. Restarting the bot to create new schema
4. Manually re-adding your records

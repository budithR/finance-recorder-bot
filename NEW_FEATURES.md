# New Features Added

## 1. Food Category Added

"Food" has been added as a default expense category. It will appear automatically when you:
- Start the bot fresh
- Use `/addcategory` command in Telegram
- View categories in the web dashboard

**Default Expense Categories (updated):**
- Food ⭐ *NEW*
- Entertainment
- Healthcare
- Transportation
- Bills
- Cloths
- Subscriptions
- Fuel
- Business
- Debit-expense

---

## 2. Filter Records by Type (Income/Expense)

You can now filter records to view only income or only expenses.

### API Endpoint

**GET** `/api/records/filter/<type>`

**Parameters:**
- `<type>` - Either "income" or "expense" (required in URL)
- `start_date` - Optional query parameter (format: YYYY-MM-DD)
- `end_date` - Optional query parameter (format: YYYY-MM-DD)

### Usage Examples

#### Get All Expenses
```
http://localhost:5000/api/records/filter/expense
```

**Response:**
```json
[
  {
    "id": 1,
    "datetime": "2025-10-24 14:30",
    "description": "Grocery shopping",
    "type": "expense",
    "category": "Food",
    "amount": 150.00,
    "created_at": "2025-10-24 14:30:00"
  },
  ...
]
```

#### Get All Income
```
http://localhost:5000/api/records/filter/income
```

#### Get Expenses for Specific Date Range
```
http://localhost:5000/api/records/filter/expense?start_date=2025-10-01&end_date=2025-10-31
```

#### Get Income for Specific Date Range
```
http://localhost:5000/api/records/filter/income?start_date=2025-10-01&end_date=2025-10-31
```

---

## How to Use These Features

### Using the Web Dashboard

You can fetch filtered data using JavaScript in your browser console:

```javascript
// Get all expenses
fetch('/api/records/filter/expense')
  .then(res => res.json())
  .then(data => console.log('Expenses:', data));

// Get all income
fetch('/api/records/filter/income')
  .then(res => res.json())
  .then(data => console.log('Income:', data));

// Get expenses for October 2025
fetch('/api/records/filter/expense?start_date=2025-10-01&end_date=2025-10-31')
  .then(res => res.json())
  .then(data => console.log('October Expenses:', data));
```

### Using with curl (Command Line)

```bash
# Get all expenses
curl http://localhost:5000/api/records/filter/expense

# Get all income
curl http://localhost:5000/api/records/filter/income

# Get expenses for date range
curl "http://localhost:5000/api/records/filter/expense?start_date=2025-10-01&end_date=2025-10-31"
```

### Using with Python

```python
import requests

# Get all expenses
response = requests.get('http://localhost:5000/api/records/filter/expense')
expenses = response.json()
print(f"Total expense records: {len(expenses)}")

# Get all income
response = requests.get('http://localhost:5000/api/records/filter/income')
income = response.json()
print(f"Total income records: {len(income)}")

# Get expenses for specific period
params = {
    'start_date': '2025-10-01',
    'end_date': '2025-10-31'
}
response = requests.get('http://localhost:5000/api/records/filter/expense', params=params)
october_expenses = response.json()
print(f"October expenses: {len(october_expenses)}")
```

---

## Integration with Your Dashboard

To add dropdown filters to your dashboard HTML, you can modify `templates/dashboard.html`:

### Example: Add Filter Buttons

```html
<!-- Add this in your dashboard HTML -->
<div class="filter-buttons">
  <button onclick="filterRecords('all')">All Records</button>
  <button onclick="filterRecords('income')">Income Only</button>
  <button onclick="filterRecords('expense')">Expenses Only</button>
</div>

<script>
function filterRecords(type) {
  let url;
  if (type === 'all') {
    url = '/api/records';
  } else {
    url = `/api/records/filter/${type}`;
  }

  fetch(url)
    .then(res => res.json())
    .then(data => {
      console.log(`${type} records:`, data);
      // Update your records table here
      displayRecords(data);
    });
}

function displayRecords(records) {
  // Your code to display records in the table
  // This depends on your current dashboard implementation
}
</script>
```

---

## Testing the New Features

### 1. Test Food Category

**Via Telegram:**
1. Send `/categories` to your bot
2. You should see "Food" in the expense categories list
3. Try `/add` and select "Food" as the category

**Via Web Dashboard:**
1. Open http://localhost:5000
2. Go to categories section
3. "Food" should appear in expense categories

### 2. Test Filter API

**Start your web dashboard:**
```bash
python web_dashboard.py
```

**Test in browser (open developer console):**
```javascript
// Test expenses filter
fetch('/api/records/filter/expense')
  .then(res => res.json())
  .then(data => console.table(data));

// Test income filter
fetch('/api/records/filter/income')
  .then(res => res.json())
  .then(data => console.table(data));
```

---

## Summary

### What Changed

**database.py:**
- Added "Food" to default expense categories list (line 81)
- Added new method: `get_records_by_type(record_type, start_date, end_date)` (lines 189-228)
- Supports both SQLite and PostgreSQL

**web_dashboard.py:**
- Added new API endpoint: `/api/records/filter/<record_type>` (lines 107-126)
- Supports optional date range filtering via query parameters

### Benefits

✅ **Food Category**: Now you can easily track food expenses separately
✅ **Type Filtering**: Quickly view only income or only expenses
✅ **Date Range Support**: Filter by type AND date range
✅ **API Ready**: Use the endpoint in any application or script
✅ **Backward Compatible**: All existing features still work

---

## Future Enhancement Ideas

If you want to extend this further:

1. **Filter by Category**: Get all records for a specific category (e.g., all "Food" expenses)
2. **Multiple Categories**: Filter by multiple categories at once
3. **Export Filtered Data**: Export only filtered records to Excel
4. **Dashboard UI**: Add visual filter dropdowns in the web interface
5. **Telegram Commands**: Add `/expenses` and `/income` commands to the bot

Let me know if you want me to implement any of these!

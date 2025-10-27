from flask import Flask, render_template, jsonify, send_file, request
from datetime import datetime, timedelta
from database import FinanceDatabase
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
import os

app = Flask(__name__)
db = FinanceDatabase()


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')


@app.route('/api/summary')
def get_summary():
    """API endpoint for summary data"""
    # Check for custom date range
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    now = datetime.now()

    # Calculate default date ranges
    week_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = week_start - timedelta(days=week_start.weekday())

    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Get summaries
    overall = db.get_summary()
    week = db.get_summary(
        week_start.strftime('%Y-%m-%d %H:%M'),
        now.strftime('%Y-%m-%d %H:%M')
    )
    month = db.get_summary(
        month_start.strftime('%Y-%m-%d %H:%M'),
        now.strftime('%Y-%m-%d %H:%M')
    )

    response_data = {
        'overall': overall,
        'week': week,
        'month': month
    }

    # Add custom range if provided
    if start_date and end_date:
        custom = db.get_summary(
            f"{start_date} 00:00",
            f"{end_date} 23:59"
        )
        response_data['custom'] = custom

    return jsonify(response_data)


@app.route('/api/records')
def get_records():
    """API endpoint for all records"""
    records = db.get_all_records()
    return jsonify(records)


@app.route('/api/records/<period>')
def get_records_by_period(period):
    """API endpoint for records by period"""
    now = datetime.now()

    if period == 'week':
        week_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        week_start = week_start - timedelta(days=week_start.weekday())
        start_date = week_start.strftime('%Y-%m-%d %H:%M')
    elif period == 'month':
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        start_date = month_start.strftime('%Y-%m-%d %H:%M')
    else:
        records = db.get_all_records()
        return jsonify(records)

    end_date = now.strftime('%Y-%m-%d %H:%M')
    records = db.get_records_by_period(start_date, end_date)

    return jsonify(records)


@app.route('/api/records/custom')
def get_records_custom():
    """API endpoint for records by custom date range"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if not start_date or not end_date:
        return jsonify({'error': 'start_date and end_date are required'}), 400

    records = db.get_records_by_period(
        f"{start_date} 00:00",
        f"{end_date} 23:59"
    )

    return jsonify(records)


@app.route('/api/records/filter/<record_type>')
def get_records_by_type(record_type):
    """API endpoint for records filtered by type (income or expense)"""
    if record_type.lower() not in ['income', 'expense']:
        return jsonify({'error': 'Invalid type. Use "income" or "expense"'}), 400

    # Check for optional date range
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if start_date and end_date:
        records = db.get_records_by_type(
            record_type,
            f"{start_date} 00:00",
            f"{end_date} 23:59"
        )
    else:
        records = db.get_records_by_type(record_type)

    return jsonify(records)


# Category management endpoints
@app.route('/api/categories')
def get_categories():
    """API endpoint for all categories"""
    income_cats = db.get_categories('income')
    expense_cats = db.get_categories('expense')

    return jsonify({
        'income': income_cats,
        'expense': expense_cats
    })


@app.route('/api/categories/<category_type>')
def get_categories_by_type(category_type):
    """API endpoint for categories by type"""
    if category_type not in ['income', 'expense']:
        return jsonify({'error': 'Invalid category type'}), 400

    categories = db.get_categories(category_type)
    return jsonify(categories)


@app.route('/api/categories/add', methods=['POST'])
def add_category():
    """API endpoint to add a new category"""
    data = request.json

    if not data or 'name' not in data or 'type' not in data:
        return jsonify({'error': 'name and type are required'}), 400

    name = data['name'].strip()
    category_type = data['type'].strip().lower()

    if category_type not in ['income', 'expense']:
        return jsonify({'error': 'type must be income or expense'}), 400

    if not name:
        return jsonify({'error': 'name cannot be empty'}), 400

    success = db.add_category(name, category_type)

    if success:
        return jsonify({'success': True, 'message': f'Category "{name}" added successfully'})
    else:
        return jsonify({'success': False, 'message': 'Category already exists'}), 409


@app.route('/api/categories/delete/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    """API endpoint to delete a category"""
    success = db.delete_category(category_id)

    if success:
        return jsonify({'success': True, 'message': 'Category deleted successfully'})
    else:
        return jsonify({'success': False, 'message': 'Failed to delete category'}), 500


@app.route('/api/summary/by-category')
def get_summary_by_category():
    """API endpoint for summary grouped by category"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if start_date and end_date:
        summary = db.get_summary_by_category(
            f"{start_date} 00:00",
            f"{end_date} 23:59"
        )
    else:
        summary = db.get_summary_by_category()

    return jsonify(summary)


@app.route('/api/export/excel')
def export_excel():
    """Export records to Excel"""
    records = db.get_all_records()

    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Financial Records"

    # Header style
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    # Headers (updated to include category)
    headers = ['ID', 'Date/Time', 'Description', 'Type', 'Category', 'Amount']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center')

    # Data
    for row_idx, record in enumerate(records, 2):
        ws.cell(row=row_idx, column=1, value=record['id'])
        ws.cell(row=row_idx, column=2, value=record['datetime'])
        ws.cell(row=row_idx, column=3, value=record['description'])
        ws.cell(row=row_idx, column=4, value=record['type'].upper())
        ws.cell(row=row_idx, column=5, value=record.get('category', 'N/A'))

        amount_cell = ws.cell(row=row_idx, column=6, value=record['amount'])
        amount_cell.number_format = '"LKR "#,##0.00'

        # Color code by type
        if record['type'] == 'income':
            amount_cell.font = Font(color="00B050")
        else:
            amount_cell.font = Font(color="FF0000")

    # Adjust column widths
    ws.column_dimensions['A'].width = 8
    ws.column_dimensions['B'].width = 18
    ws.column_dimensions['C'].width = 30
    ws.column_dimensions['D'].width = 12
    ws.column_dimensions['E'].width = 20
    ws.column_dimensions['F'].width = 15

    # Add summary sheet
    summary_ws = wb.create_sheet("Summary")
    summary = db.get_summary()

    summary_ws['A1'] = "Financial Summary"
    summary_ws['A1'].font = Font(bold=True, size=14)

    summary_ws['A3'] = "Total Income:"
    summary_ws['B3'] = summary['income']
    summary_ws['B3'].number_format = '"LKR "#,##0.00'
    summary_ws['B3'].font = Font(color="00B050", bold=True)

    summary_ws['A4'] = "Total Expenses:"
    summary_ws['B4'] = summary['expense']
    summary_ws['B4'].number_format = '"LKR "#,##0.00'
    summary_ws['B4'].font = Font(color="FF0000", bold=True)

    summary_ws['A5'] = "Balance:"
    summary_ws['B5'] = summary['balance']
    summary_ws['B5'].number_format = '"LKR "#,##0.00'
    summary_ws['B5'].font = Font(bold=True, size=12)

    summary_ws.column_dimensions['A'].width = 20
    summary_ws.column_dimensions['B'].width = 15

    # Add category breakdown sheet
    category_ws = wb.create_sheet("By Category")
    category_summary = db.get_summary_by_category()

    category_ws['A1'] = "Breakdown by Category"
    category_ws['A1'].font = Font(bold=True, size=14)

    row = 3
    category_ws[f'A{row}'] = "INCOME CATEGORIES"
    category_ws[f'A{row}'].font = Font(bold=True, color="00B050")
    row += 1

    for cat_data in category_summary['income']:
        category_ws[f'A{row}'] = cat_data['category']
        category_ws[f'B{row}'] = cat_data['total']
        category_ws[f'B{row}'].number_format = '"LKR "#,##0.00'
        category_ws[f'C{row}'] = f"{cat_data['count']} records"
        row += 1

    row += 1
    category_ws[f'A{row}'] = "EXPENSE CATEGORIES"
    category_ws[f'A{row}'].font = Font(bold=True, color="FF0000")
    row += 1

    for cat_data in category_summary['expense']:
        category_ws[f'A{row}'] = cat_data['category']
        category_ws[f'B{row}'] = cat_data['total']
        category_ws[f'B{row}'].number_format = '"LKR "#,##0.00'
        category_ws[f'C{row}'] = f"{cat_data['count']} records"
        row += 1

    category_ws.column_dimensions['A'].width = 25
    category_ws.column_dimensions['B'].width = 15
    category_ws.column_dimensions['C'].width = 15

    # Save file
    filename = f"finance_records_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filepath = os.path.join('/tmp', filename)
    wb.save(filepath)

    return send_file(
        filepath,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )


# Demo data endpoints
@app.route('/api/demo/generate', methods=['POST'])
def generate_demo_data():
    """Generate demo data"""
    success = db.generate_demo_data()

    if success:
        return jsonify({'success': True, 'message': 'Demo data generated successfully!'})
    else:
        return jsonify({'success': False, 'message': 'Database already has records. Clear all records first.'}), 400


@app.route('/api/demo/clear', methods=['POST'])
def clear_demo_data():
    """Clear all records"""
    success = db.clear_all_records()

    if success:
        return jsonify({'success': True, 'message': 'All records cleared successfully!'})
    else:
        return jsonify({'success': False, 'message': 'Failed to clear records'}), 500


# Chart data endpoints
@app.route('/api/charts/monthly')
def get_monthly_chart_data():
    """Get monthly chart data"""
    year = request.args.get('year', type=int)

    if not year:
        year = datetime.now().year

    data = db.get_monthly_data(year)
    return jsonify(data)


@app.route('/api/charts/weekly')
def get_weekly_chart_data():
    """Get weekly chart data"""
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)

    if not year or not month:
        now = datetime.now()
        year = now.year
        month = now.month

    data = db.get_weekly_data(year, month)
    return jsonify(data)


if __name__ == '__main__':
    # Get port from environment variable (for cloud deployment) or use 5000 for local
    port = int(os.getenv('PORT', 5000))

    # Check if running in production (Render sets RENDER environment variable)
    is_production = os.getenv('RENDER') is not None

    if is_production:
        print(f"Starting dashboard in production mode on port {port}")
        # In production, gunicorn will handle the app, but this allows direct python execution too
        app.run(host='0.0.0.0', port=port, debug=False)
    else:
        print(f"Starting dashboard on http://localhost:{port}")
        print("Press Ctrl+C to stop")
        app.run(debug=True, host='0.0.0.0', port=port)

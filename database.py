import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional

class FinanceDatabase:
    def __init__(self, db_path='finance_records.db'):
        # Check if DATABASE_URL environment variable exists (for PostgreSQL)
        self.use_postgres = os.getenv('DATABASE_URL') is not None

        if self.use_postgres:
            import psycopg2
            from psycopg2.extras import RealDictCursor
            self.db_url = os.getenv('DATABASE_URL')
            self.psycopg2 = psycopg2
            self.RealDictCursor = RealDictCursor
        else:
            self.db_path = db_path

        self.init_db()

    def get_connection(self):
        """Get database connection (SQLite or PostgreSQL)"""
        if self.use_postgres:
            return self.psycopg2.connect(self.db_url)
        else:
            return sqlite3.connect(self.db_path)

    def init_db(self):
        """Initialize the database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if self.use_postgres:
            # PostgreSQL syntax
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS records (
                    id SERIAL PRIMARY KEY,
                    datetime TEXT NOT NULL,
                    description TEXT NOT NULL,
                    type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    type TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        else:
            # SQLite syntax
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    datetime TEXT NOT NULL,
                    description TEXT NOT NULL,
                    type TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount REAL NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    type TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')

        # Insert default expense categories
        default_expense_categories = [
            'Food', 'Entertainment', 'Healthcare', 'Transportation', 'Bills',
            'Cloths', 'Subscriptions', 'Fuel', 'Business', 'Debit-expense'
        ]

        # Insert default income categories
        default_income_categories = [
            'Salary', 'Business-income', 'Debit-income'
        ]

        for category in default_expense_categories:
            if self.use_postgres:
                cursor.execute('''
                    INSERT INTO categories (name, type)
                    VALUES (%s, %s)
                    ON CONFLICT (name) DO NOTHING
                ''', (category, 'expense'))
            else:
                cursor.execute('''
                    INSERT OR IGNORE INTO categories (name, type)
                    VALUES (?, ?)
                ''', (category, 'expense'))

        for category in default_income_categories:
            if self.use_postgres:
                cursor.execute('''
                    INSERT INTO categories (name, type)
                    VALUES (%s, %s)
                    ON CONFLICT (name) DO NOTHING
                ''', (category, 'income'))
            else:
                cursor.execute('''
                    INSERT OR IGNORE INTO categories (name, type)
                    VALUES (?, ?)
                ''', (category, 'income'))

        conn.commit()
        conn.close()

    def add_record(self, datetime_str: str, description: str, record_type: str, category: str, amount: float) -> int:
        """Add a new financial record"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if self.use_postgres:
            cursor.execute('''
                INSERT INTO records (datetime, description, type, category, amount)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            ''', (datetime_str, description, record_type.lower(), category, amount))
            record_id = cursor.fetchone()[0]
        else:
            cursor.execute('''
                INSERT INTO records (datetime, description, type, category, amount)
                VALUES (?, ?, ?, ?, ?)
            ''', (datetime_str, description, record_type.lower(), category, amount))
            record_id = cursor.lastrowid

        conn.commit()
        conn.close()

        return record_id

    def get_all_records(self) -> List[Dict]:
        """Get all financial records"""
        conn = self.get_connection()

        if self.use_postgres:
            cursor = conn.cursor(cursor_factory=self.RealDictCursor)
            cursor.execute('SELECT * FROM records ORDER BY datetime DESC')
            rows = cursor.fetchall()
            records = [dict(row) for row in rows]
        else:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM records ORDER BY datetime DESC')
            rows = cursor.fetchall()
            records = [dict(row) for row in rows]

        conn.close()
        return records

    def get_records_by_period(self, start_date: str, end_date: str) -> List[Dict]:
        """Get records within a date range"""
        conn = self.get_connection()

        if self.use_postgres:
            cursor = conn.cursor(cursor_factory=self.RealDictCursor)
            cursor.execute('''
                SELECT * FROM records
                WHERE datetime BETWEEN %s AND %s
                ORDER BY datetime DESC
            ''', (start_date, end_date))
            rows = cursor.fetchall()
            records = [dict(row) for row in rows]
        else:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM records
                WHERE datetime BETWEEN ? AND ?
                ORDER BY datetime DESC
            ''', (start_date, end_date))
            rows = cursor.fetchall()
            records = [dict(row) for row in rows]

        conn.close()
        return records

    def get_records_by_type(self, record_type: str, start_date: Optional[str] = None, end_date: Optional[str] = None) -> List[Dict]:
        """Get records filtered by type (income or expense)"""
        conn = self.get_connection()

        if self.use_postgres:
            cursor = conn.cursor(cursor_factory=self.RealDictCursor)
            if start_date and end_date:
                cursor.execute('''
                    SELECT * FROM records
                    WHERE type = %s AND datetime BETWEEN %s AND %s
                    ORDER BY datetime DESC
                ''', (record_type.lower(), start_date, end_date))
            else:
                cursor.execute('''
                    SELECT * FROM records
                    WHERE type = %s
                    ORDER BY datetime DESC
                ''', (record_type.lower(),))
            rows = cursor.fetchall()
            records = [dict(row) for row in rows]
        else:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            if start_date and end_date:
                cursor.execute('''
                    SELECT * FROM records
                    WHERE type = ? AND datetime BETWEEN ? AND ?
                    ORDER BY datetime DESC
                ''', (record_type.lower(), start_date, end_date))
            else:
                cursor.execute('''
                    SELECT * FROM records
                    WHERE type = ?
                    ORDER BY datetime DESC
                ''', (record_type.lower(),))
            rows = cursor.fetchall()
            records = [dict(row) for row in rows]

        conn.close()
        return records

    def get_summary(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict:
        """Get income and expense summary"""
        conn = self.get_connection()
        cursor = conn.cursor()

        if start_date and end_date:
            if self.use_postgres:
                cursor.execute('''
                    SELECT
                        type,
                        SUM(amount) as total,
                        COUNT(*) as count
                    FROM records
                    WHERE datetime BETWEEN %s AND %s
                    GROUP BY type
                ''', (start_date, end_date))
            else:
                cursor.execute('''
                    SELECT
                        type,
                        SUM(amount) as total,
                        COUNT(*) as count
                    FROM records
                    WHERE datetime BETWEEN ? AND ?
                    GROUP BY type
                ''', (start_date, end_date))
        else:
            cursor.execute('''
                SELECT
                    type,
                    SUM(amount) as total,
                    COUNT(*) as count
                FROM records
                GROUP BY type
            ''')

        rows = cursor.fetchall()
        conn.close()

        summary = {
            'income': 0,
            'expense': 0,
            'income_count': 0,
            'expense_count': 0
        }

        for row in rows:
            if row[0] == 'income':
                summary['income'] = row[1]
                summary['income_count'] = row[2]
            elif row[0] == 'expense':
                summary['expense'] = row[1]
                summary['expense_count'] = row[2]

        summary['balance'] = summary['income'] - summary['expense']

        return summary

    def get_summary_by_category(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict:
        """Get summary grouped by category"""
        conn = self.get_connection()

        if self.use_postgres:
            cursor = conn.cursor(cursor_factory=self.RealDictCursor)
            if start_date and end_date:
                cursor.execute('''
                    SELECT
                        type,
                        category,
                        SUM(amount) as total,
                        COUNT(*) as count
                    FROM records
                    WHERE datetime BETWEEN %s AND %s
                    GROUP BY type, category
                    ORDER BY total DESC
                ''', (start_date, end_date))
            else:
                cursor.execute('''
                    SELECT
                        type,
                        category,
                        SUM(amount) as total,
                        COUNT(*) as count
                    FROM records
                    GROUP BY type, category
                    ORDER BY total DESC
                ''')
        else:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            if start_date and end_date:
                cursor.execute('''
                    SELECT
                        type,
                        category,
                        SUM(amount) as total,
                        COUNT(*) as count
                    FROM records
                    WHERE datetime BETWEEN ? AND ?
                    GROUP BY type, category
                    ORDER BY total DESC
                ''', (start_date, end_date))
            else:
                cursor.execute('''
                    SELECT
                        type,
                        category,
                        SUM(amount) as total,
                        COUNT(*) as count
                    FROM records
                    GROUP BY type, category
                    ORDER BY total DESC
                ''')

        rows = cursor.fetchall()
        conn.close()

        result = {
            'income': [],
            'expense': []
        }

        for row in rows:
            category_data = {
                'category': row['category'],
                'total': row['total'],
                'count': row['count']
            }
            result[row['type']].append(category_data)

        return result

    # Category management methods
    def get_categories(self, category_type: Optional[str] = None) -> List[Dict]:
        """Get all categories or categories of a specific type"""
        conn = self.get_connection()

        if self.use_postgres:
            cursor = conn.cursor(cursor_factory=self.RealDictCursor)
            if category_type:
                cursor.execute('SELECT * FROM categories WHERE type = %s ORDER BY name', (category_type,))
            else:
                cursor.execute('SELECT * FROM categories ORDER BY type, name')
            rows = cursor.fetchall()
            categories = [dict(row) for row in rows]
        else:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            if category_type:
                cursor.execute('SELECT * FROM categories WHERE type = ? ORDER BY name', (category_type,))
            else:
                cursor.execute('SELECT * FROM categories ORDER BY type, name')
            rows = cursor.fetchall()
            categories = [dict(row) for row in rows]

        conn.close()
        return categories

    def add_category(self, name: str, category_type: str) -> bool:
        """Add a new category"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            if self.use_postgres:
                cursor.execute('''
                    INSERT INTO categories (name, type)
                    VALUES (%s, %s)
                ''', (name, category_type.lower()))
            else:
                cursor.execute('''
                    INSERT INTO categories (name, type)
                    VALUES (?, ?)
                ''', (name, category_type.lower()))

            conn.commit()
            conn.close()
            return True
        except Exception:
            # Category already exists (IntegrityError) or other error
            return False

    def delete_category(self, category_id: int) -> bool:
        """Delete a category"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            if self.use_postgres:
                cursor.execute('DELETE FROM categories WHERE id = %s', (category_id,))
            else:
                cursor.execute('DELETE FROM categories WHERE id = ?', (category_id,))

            conn.commit()
            conn.close()
            return True
        except:
            return False

    def get_category_names(self, category_type: str) -> List[str]:
        """Get list of category names for a specific type"""
        categories = self.get_categories(category_type)
        return [cat['name'] for cat in categories]

    def get_monthly_data(self, year: int) -> Dict:
        """Get income and expense data for each month of a year"""
        conn = self.get_connection()
        cursor = conn.cursor()

        monthly_data = {
            'months': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
            'income': [0] * 12,
            'expense': [0] * 12
        }

        for month in range(1, 13):
            start_date = f"{year}-{month:02d}-01 00:00"
            if month == 12:
                end_date = f"{year}-12-31 23:59"
            else:
                end_date = f"{year}-{month:02d}-31 23:59"

            if self.use_postgres:
                cursor.execute('''
                    SELECT type, SUM(amount) as total
                    FROM records
                    WHERE datetime BETWEEN %s AND %s
                    GROUP BY type
                ''', (start_date, end_date))
            else:
                cursor.execute('''
                    SELECT type, SUM(amount) as total
                    FROM records
                    WHERE datetime BETWEEN ? AND ?
                    GROUP BY type
                ''', (start_date, end_date))

            results = cursor.fetchall()
            for row in results:
                if row[0] == 'income':
                    monthly_data['income'][month - 1] = row[1]
                elif row[0] == 'expense':
                    monthly_data['expense'][month - 1] = row[1]

        conn.close()
        return monthly_data

    def get_weekly_data(self, year: int, month: int) -> Dict:
        """Get income and expense data for each week of a specific month"""
        from datetime import datetime, timedelta
        import calendar

        conn = self.get_connection()
        cursor = conn.cursor()

        # Get number of days in month
        _, num_days = calendar.monthrange(year, month)

        # Calculate weeks
        weeks = []
        week_labels = []
        current_week_start = 1

        for day in range(1, num_days + 1):
            date_obj = datetime(year, month, day)
            # If it's Sunday or last day of month, end the week
            if date_obj.weekday() == 6 or day == num_days:
                weeks.append((current_week_start, day))
                week_labels.append(f"Week {len(weeks)}")
                current_week_start = day + 1

        weekly_data = {
            'weeks': week_labels,
            'income': [0] * len(weeks),
            'expense': [0] * len(weeks)
        }

        for idx, (start_day, end_day) in enumerate(weeks):
            start_date = f"{year}-{month:02d}-{start_day:02d} 00:00"
            end_date = f"{year}-{month:02d}-{end_day:02d} 23:59"

            if self.use_postgres:
                cursor.execute('''
                    SELECT type, SUM(amount) as total
                    FROM records
                    WHERE datetime BETWEEN %s AND %s
                    GROUP BY type
                ''', (start_date, end_date))
            else:
                cursor.execute('''
                    SELECT type, SUM(amount) as total
                    FROM records
                    WHERE datetime BETWEEN ? AND ?
                    GROUP BY type
                ''', (start_date, end_date))

            results = cursor.fetchall()
            for row in results:
                if row[0] == 'income':
                    weekly_data['income'][idx] = row[1]
                elif row[0] == 'expense':
                    weekly_data['expense'][idx] = row[1]

        conn.close()
        return weekly_data

    def generate_demo_data(self) -> bool:
        """Generate demo financial data for testing"""
        from datetime import datetime, timedelta
        import random

        conn = self.get_connection()
        cursor = conn.cursor()

        # Check if demo data already exists
        cursor.execute('SELECT COUNT(*) FROM records')
        count = cursor.fetchone()[0]

        if count > 0:
            conn.close()
            return False  # Don't generate if data already exists

        # Get categories
        income_categories = self.get_category_names('income')
        expense_categories = self.get_category_names('expense')

        if not income_categories or not expense_categories:
            conn.close()
            return False

        # Generate data for the past 12 months
        current_date = datetime.now()
        demo_records = []

        for months_ago in range(12):
            # Calculate the target month
            target_date = current_date - timedelta(days=months_ago * 30)
            year = target_date.year
            month = target_date.month

            # Generate 15-25 records per month
            num_records = random.randint(15, 25)

            for _ in range(num_records):
                # Random day in the month
                day = random.randint(1, 28)
                hour = random.randint(8, 20)
                minute = random.randint(0, 59)

                record_datetime = f"{year}-{month:02d}-{day:02d} {hour:02d}:{minute:02d}"

                # 60% chance of expense, 40% chance of income
                if random.random() < 0.6:
                    record_type = 'expense'
                    category = random.choice(expense_categories)
                    amount = round(random.uniform(5, 500), 2)
                    descriptions = [
                        f"Purchase at store",
                        f"Payment for {category}",
                        f"{category} expense",
                        f"Monthly {category}",
                        f"Shopping - {category}"
                    ]
                else:
                    record_type = 'income'
                    category = random.choice(income_categories)
                    amount = round(random.uniform(100, 3000), 2)
                    descriptions = [
                        f"{category} payment",
                        f"Received {category}",
                        f"{category} deposit",
                        f"Monthly {category}",
                        f"{category} transfer"
                    ]

                description = random.choice(descriptions)

                demo_records.append((record_datetime, description, record_type, category, amount))

        # Insert all demo records
        if self.use_postgres:
            cursor.executemany('''
                INSERT INTO records (datetime, description, type, category, amount)
                VALUES (%s, %s, %s, %s, %s)
            ''', demo_records)
        else:
            cursor.executemany('''
                INSERT INTO records (datetime, description, type, category, amount)
                VALUES (?, ?, ?, ?, ?)
            ''', demo_records)

        conn.commit()
        conn.close()

        return True

    def clear_all_records(self) -> bool:
        """Clear all financial records (but keep categories)"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('DELETE FROM records')

            conn.commit()
            conn.close()
            return True
        except:
            return False

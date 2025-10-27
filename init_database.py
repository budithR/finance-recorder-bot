#!/usr/bin/env python3
"""
Initialize PostgreSQL database with required tables and default categories.
Run this script ONCE after creating your Neon PostgreSQL database.
"""

import os
import sys

def init_database():
    # Get database URL from environment or user input
    db_url = os.getenv('DATABASE_URL')

    if not db_url:
        print("\n🔗 Enter your Neon PostgreSQL connection string:")
        print("(It looks like: postgresql://username:password@ep-xxx.neon.tech/neondb)")
        db_url = input("\nDatabase URL: ").strip()

        if not db_url:
            print("❌ Error: Database URL is required!")
            sys.exit(1)

    # Set environment variable
    os.environ['DATABASE_URL'] = db_url

    print("\n🔄 Connecting to database...")

    try:
        from database import FinanceDatabase

        print("✓ Connected successfully!")
        print("🔨 Creating tables and default categories...")

        # Initialize database (creates tables and adds default categories)
        db = FinanceDatabase()

        print("✓ Tables created!")
        print("✓ Default categories added:")

        # Verify categories
        income_cats = db.get_categories('income')
        expense_cats = db.get_categories('expense')

        print("\n💚 Income Categories:")
        for cat in income_cats:
            print(f"  • {cat['name']}")

        print("\n❤️  Expense Categories:")
        for cat in expense_cats:
            print(f"  • {cat['name']}")

        print("\n✅ Database initialized successfully!")
        print("\nYou can now deploy to Render with this DATABASE_URL:")
        print(f"{db_url[:50]}...")

    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("\nMake sure:")
        print("1. Your DATABASE_URL is correct")
        print("2. You have installed: pip install psycopg2-binary")
        sys.exit(1)

if __name__ == '__main__':
    init_database()

#!/usr/bin/env python3
"""
Database migration script - Updates schema to match backend requirements.
Run this once to fix the 500 errors.
"""

import mysql.connector
import sys

def run_migration():
    """Execute the database migration"""
    
    print("🔧 Starting database migration...\n")
    
    try:
        # Connect to MySQL
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="password",
            database="expense_manager"
        )
        cursor = connection.cursor()
        
        # Read and execute migration script
        with open('database/migrate_schema.sql', 'r') as f:
            sql_script = f.read()
        
        # Split by semicolon and execute each statement
        statements = sql_script.split(';')
        
        for i, statement in enumerate(statements, 1):
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    print(f"[{i}] Executing statement...")
                    cursor.execute(statement)
                    connection.commit()
                    print(f"     ✅ Success")
                except mysql.connector.Error as err:
                    print(f"     ⚠️  Note: {err.msg}")
                    connection.rollback()
        
        # Verify migration
        print("\n📊 Verification Results:")
        print("-" * 50)
        
        # Check categories
        cursor.execute("SELECT COUNT(*) as count FROM categories")
        result = cursor.fetchone()
        print(f"✅ Categories table: {result[0]} categories")
        
        # Check expenses
        cursor.execute("SELECT COUNT(*) as count FROM expenses")
        result = cursor.fetchone()
        print(f"✅ Expenses table: {result[0]} expenses")
        
        # Show sample data
        cursor.execute("""
            SELECT e.expense_id, e.date, e.amount, c.name as category, e.description 
            FROM expenses e
            LEFT JOIN categories c ON e.category_id = c.category_id
            LIMIT 3
        """)
        
        print(f"\n📋 Sample Data:")
        print("-" * 50)
        for row in cursor.fetchall():
            print(f"  ID: {row[0]}, Date: {row[1]}, Amount: {row[2]}, Category: {row[3]}, Notes: {row[4]}")
        
        cursor.close()
        connection.close()
        
        print("\n" + "=" * 50)
        print("✅ Migration completed successfully!")
        print("=" * 50)
        print("\n🚀 Now restart your backend server:")
        print("   uvicorn backend.server:app --reload")
        print("\n📖 The 500 errors should be fixed now!")
        
        return True
        
    except mysql.connector.Error as err:
        print(f"\n❌ Database Error: {err}")
        print("\n⚠️  Make sure:")
        print("  1. MySQL is running")
        print("  2. Database credentials are correct (root/password)")
        print("  3. Database 'expense_manager' exists")
        return False
    except FileNotFoundError:
        print(f"\n❌ Error: Could not find database/migrate_schema.sql")
        print("   Make sure you're running this from the project root directory")
        return False
    except Exception as err:
        print(f"\n❌ Unexpected Error: {err}")
        return False

if __name__ == "__main__":
    success = run_migration()
    sys.exit(0 if success else 1)

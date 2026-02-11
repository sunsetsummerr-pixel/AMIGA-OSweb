import sqlite3
from datetime import datetime

DATABASE = 'inventory.db'

def migrate_database():
    """Migrate existing database to new schema with CEO/Foreman roles"""
    print("=" * 60)
    print("AMIGA OS Inventory System - Database Migration")
    print("=" * 60)
    print()
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    try:
        # 1. Check and update users table
        print("📋 Checking users table...")
        c.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in c.fetchall()]
        
        if 'full_name' not in columns:
            print("  → Adding full_name column...")
            c.execute('ALTER TABLE users ADD COLUMN full_name TEXT')
            print("  ✓ Column added")
        
        if 'created_at' not in columns:
            print("  → Adding created_at column...")
            c.execute('ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP')
            print("  ✓ Column added")
        
        # 2. Migrate old roles to new roles
        print("\n🔄 Migrating user roles...")
        
        # Check for old 'owner' role
        c.execute("SELECT * FROM users WHERE username = 'owner'")
        owner = c.fetchone()
        
        # Check for old 'admin' role
        c.execute("SELECT * FROM users WHERE username = 'admin'")
        admin = c.fetchone()
        
        # Check if new roles exist
        c.execute("SELECT * FROM users WHERE username = 'ceo'")
        ceo_exists = c.fetchone()
        
        c.execute("SELECT * FROM users WHERE username = 'foreman'")
        foreman_exists = c.fetchone()
        
        # Migrate owner/admin to CEO
        if (owner or admin) and not ceo_exists:
            print("  → Converting owner/admin to CEO...")
            if owner:
                c.execute("UPDATE users SET username = 'ceo', role = 'ceo', full_name = 'Chief Executive Officer' WHERE username = 'owner'")
            elif admin:
                c.execute("UPDATE users SET username = 'ceo', role = 'ceo', full_name = 'Chief Executive Officer' WHERE username = 'admin'")
            print("  ✓ CEO account created")
        elif not ceo_exists:
            print("  → Creating CEO account...")
            c.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                     ('ceo', 'ceo123', 'ceo', 'Chief Executive Officer'))
            print("  ✓ CEO account created")
        else:
            print("  ✓ CEO account already exists")
        
        # Migrate assistant to Foreman
        c.execute("SELECT * FROM users WHERE username = 'assistant'")
        assistant = c.fetchone()
        
        if assistant and not foreman_exists:
            print("  → Converting assistant to Foreman...")
            c.execute("UPDATE users SET username = 'foreman', role = 'foreman', full_name = 'Site Foreman' WHERE username = 'assistant'")
            print("  ✓ Foreman account created")
        elif not foreman_exists:
            print("  → Creating Foreman account...")
            c.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                     ('foreman', 'foreman123', 'foreman', 'Site Foreman'))
            print("  ✓ Foreman account created")
        else:
            print("  ✓ Foreman account already exists")
        
        # 3. Check stock_movements table
        print("\n📦 Checking stock_movements table...")
        c.execute("PRAGMA table_info(stock_movements)")
        columns = [col[1] for col in c.fetchall()]
        
        if 'unit_cost' not in columns:
            print("  → Adding unit_cost column...")
            c.execute('ALTER TABLE stock_movements ADD COLUMN unit_cost REAL DEFAULT 0')
            print("  ✓ Column added")
        
        if 'performed_by' not in columns:
            print("  → Adding performed_by column...")
            c.execute('ALTER TABLE stock_movements ADD COLUMN performed_by TEXT')
            print("  ✓ Column added")
        
        # 4. Check budget table
        print("\n💰 Checking budget table...")
        c.execute('''CREATE TABLE IF NOT EXISTS budget (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_type TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            reference TEXT,
            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            performed_by TEXT
        )''')
        print("  ✓ Budget table ready")
        
        # 5. Create activity log table
        print("\n📝 Checking activity log table...")
        c.execute('''CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        print("  ✓ Activity log table ready")
        
        # 6. Initialize budget from existing stock movements if needed
        c.execute("SELECT COUNT(*) FROM budget")
        budget_count = c.fetchone()[0]
        
        if budget_count == 0:
            print("\n💵 Initializing budget from stock history...")
            c.execute('''
                SELECT sm.item_code, sm.item_name, sm.quantity, sm.movement_date, 
                       COALESCE(sm.unit_cost, i.unit_price, 0) as price
                FROM stock_movements sm
                LEFT JOIN inventory i ON sm.item_code = i.item_code
                WHERE sm.movement_type = 'IN'
            ''')
            stock_ins = c.fetchall()
            
            if stock_ins:
                total_cost = 0
                for item_code, item_name, quantity, date, price in stock_ins:
                    cost = quantity * price
                    total_cost += cost
                    c.execute('''INSERT INTO budget 
                        (transaction_type, amount, description, reference, transaction_date, performed_by) 
                        VALUES (?, ?, ?, ?, ?, ?)''',
                        ('WITHDRAW', cost, 
                         f'Stock In: {item_name} ({quantity} units)',
                         f'Migrated from {item_code}',
                         date,
                         'system_migration'))
                
                print(f"  ✓ Created {len(stock_ins)} budget entries (Total: ₱{total_cost:,.2f})")
            else:
                print("  ℹ️  No stock movements to migrate")
        else:
            print("  ✓ Budget already initialized")
        
        # Commit all changes
        conn.commit()
        
        print("\n" + "=" * 60)
        print("✅ MIGRATION COMPLETED SUCCESSFULLY!")
        print("=" * 60)
        print()
        print("📊 Summary:")
        print("   • Users table updated with new schema")
        print("   • Roles migrated: owner/admin → CEO, assistant → Foreman")
        print("   • Stock movements table enhanced")
        print("   • Budget table initialized")
        print("   • Activity log table created")
        print()
        print("🔐 Login Credentials:")
        print("   ┌──────────────────────────────────────────┐")
        print("   │ CEO Account (Full Access)               │")
        print("   │   Username: ceo                          │")
        print("   │   Password: ceo123                       │")
        print("   ├──────────────────────────────────────────┤")
        print("   │ Foreman Account (Stock Management)      │")
        print("   │   Username: foreman                      │")
        print("   │   Password: foreman123                   │")
        print("   └──────────────────────────────────────────┘")
        print()
        print("⚠️  IMPORTANT: Change these default passwords in production!")
        print()
        
    except Exception as e:
        print(f"\n❌ Error during migration: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    migrate_database()

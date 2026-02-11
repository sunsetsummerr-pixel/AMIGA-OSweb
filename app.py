from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime, timedelta
import sqlite3
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'amiga-construction-inventory-2024-secure-key')
app.permanent_session_lifetime = timedelta(hours=8)

DATABASE = 'inventory.db'

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with app.app_context():
        db = get_db()
        c = db.cursor()
        
        # Create users table with all columns
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )''')
        
        # Check if full_name column exists, add if not
        c.execute("PRAGMA table_info(users)")
        columns = [col[1] for col in c.fetchall()]
        
        if 'full_name' not in columns:
            c.execute('ALTER TABLE users ADD COLUMN full_name TEXT')
            print("✓ Added full_name column to users table")
        
        if 'created_at' not in columns:
            c.execute('ALTER TABLE users ADD COLUMN created_at TIMESTAMP')
            print("✓ Added created_at column to users table")
        
        # Create inventory table
        c.execute('''CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_code TEXT UNIQUE NOT NULL,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            unit TEXT NOT NULL,
            current_stock REAL DEFAULT 0,
            min_stock_level REAL DEFAULT 10,
            unit_price REAL DEFAULT 0,
            location TEXT,
            last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Create budget table
        c.execute('''CREATE TABLE IF NOT EXISTS budget (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_type TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            reference TEXT,
            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            performed_by TEXT
        )''')
        
        # Create stock_movements table
        c.execute('''CREATE TABLE IF NOT EXISTS stock_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_code TEXT NOT NULL,
            item_name TEXT NOT NULL,
            movement_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit_cost REAL DEFAULT 0,
            reference_number TEXT,
            supplier TEXT,
            project_site TEXT,
            requested_by TEXT,
            notes TEXT,
            movement_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Check if performed_by column exists in stock_movements
        c.execute("PRAGMA table_info(stock_movements)")
        columns = [col[1] for col in c.fetchall()]
        if 'performed_by' not in columns:
            c.execute('ALTER TABLE stock_movements ADD COLUMN performed_by TEXT')
            print("✓ Added performed_by column to stock_movements table")
        
        # Create activity log table
        c.execute('''CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Migrate old roles to new roles
        c.execute("SELECT * FROM users WHERE username IN ('owner', 'admin')")
        old_admin = c.fetchone()
        
        c.execute("SELECT * FROM users WHERE username = 'ceo'")
        ceo_exists = c.fetchone()
        
        if old_admin and not ceo_exists:
            # Convert old admin/owner to CEO
            c.execute("UPDATE users SET username = 'ceo', role = 'ceo', full_name = 'Chief Executive Officer' WHERE username = ?", 
                     (old_admin['username'],))
            print(f"✓ Converted {old_admin['username']} to CEO")
        elif not ceo_exists:
            # Create new CEO account
            c.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                     ('ceo', 'ceo123', 'ceo', 'Chief Executive Officer'))
            print("✓ Created CEO account")
        
        # Migrate assistant to foreman
        c.execute("SELECT * FROM users WHERE username = 'assistant'")
        old_assistant = c.fetchone()
        
        c.execute("SELECT * FROM users WHERE username = 'foreman'")
        foreman_exists = c.fetchone()
        
        if old_assistant and not foreman_exists:
            # Convert assistant to foreman
            c.execute("UPDATE users SET username = 'foreman', role = 'foreman', full_name = 'Site Foreman' WHERE username = 'assistant'")
            print("✓ Converted assistant to Foreman")
        elif not foreman_exists:
            # Create new foreman account
            c.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
                     ('foreman', 'foreman123', 'foreman', 'Site Foreman'))
            print("✓ Created Foreman account")
        
        # Initialize sample inventory if empty (optional)
        c.execute("SELECT COUNT(*) as count FROM inventory")
        if c.fetchone()['count'] == 0:
            materials = [
                ('PVC-P-2', 'PVC Pipe 2"', 'PVC Pipes', 'pcs', 50, 10, 45.00, 'Warehouse A'),
                ('PVC-P-3', 'PVC Pipe 3"', 'PVC Pipes', 'pcs', 40, 10, 75.00, 'Warehouse A'),
                ('PVC-P-4', 'PVC Pipe 4"', 'PVC Pipes', 'pcs', 30, 10, 120.00, 'Warehouse A'),
                ('PPR-P-20', 'PPR Pipe 20mm PN20', 'PPR Pipes', 'pcs', 60, 15, 85.00, 'Warehouse B'),
                ('PPR-P-25', 'PPR Pipe 25mm PN20', 'PPR Pipes', 'pcs', 50, 15, 125.00, 'Warehouse B'),
                ('VLV-GK-1', 'Gate Valve Kitz Brand 1"', 'Valves', 'pcs', 10, 3, 350.00, 'Warehouse C'),
                ('CHM-SC', 'Solvent Cement', 'Chemicals', 'pcs', 30, 10, 125.00, 'Storage'),
                ('PNT-RO-QT', 'Red Oxide Paint', 'Paint', 'quart', 25, 8, 165.00, 'Storage'),
            ]
            
            for mat in materials:
                c.execute('''INSERT INTO inventory 
                    (item_code, item_name, category, unit, current_stock, min_stock_level, unit_price, location) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)''', mat)
            print("✓ Added sample inventory items")
        
        db.commit()
        db.close()
        print("\n✅ Database initialized successfully!")

def log_activity(username, action, details=''):
    """Log user activities for audit trail"""
    try:
        db = get_db()
        db.execute('INSERT INTO activity_log (username, action, details) VALUES (?, ?, ?)',
                  (username, action, details))
        db.commit()
        db.close()
    except:
        pass  # Don't fail if logging fails

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def ceo_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'ceo':
            flash('Access denied. CEO privileges required.', 'error')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('splash.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('Please enter both username and password.', 'error')
            return render_template('login.html')
        
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username = ? AND password = ?',
                         (username, password)).fetchone()
        db.close()
        
        if user:
            session.permanent = True
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name'] if user['full_name'] else user['username']
            
            log_activity(username, 'LOGIN', f'User logged in as {user["role"]}')
            flash(f'Welcome back, {session["full_name"]}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
            log_activity(username, 'LOGIN_FAILED', 'Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    username = session.get('username', 'Unknown')
    log_activity(username, 'LOGOUT', 'User logged out')
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    
    total_items = db.execute('SELECT COUNT(*) as count FROM inventory').fetchone()['count']
    total_value = db.execute('SELECT SUM(current_stock * unit_price) as value FROM inventory').fetchone()['value'] or 0
    low_stock = db.execute('SELECT COUNT(*) as count FROM inventory WHERE current_stock <= min_stock_level AND current_stock > 0').fetchone()['count']
    out_of_stock = db.execute('SELECT COUNT(*) as count FROM inventory WHERE current_stock = 0').fetchone()['count']
    
    low_stock_items = db.execute('''SELECT * FROM inventory 
        WHERE current_stock <= min_stock_level 
        ORDER BY current_stock ASC LIMIT 10''').fetchall()
    
    recent_movements = db.execute('''SELECT * FROM stock_movements 
        ORDER BY movement_date DESC LIMIT 10''').fetchall()
    
    db.close()
    return render_template('dashboard.html',
                         total_items=total_items,
                         total_value=total_value,
                         low_stock=low_stock,
                         out_of_stock=out_of_stock,
                         low_stock_items=low_stock_items,
                         recent_movements=recent_movements)

@app.route('/inventory')
@login_required
def inventory():
    db = get_db()
    
    category_filter = request.args.get('category', '')
    search = request.args.get('search', '')
    
    query = 'SELECT * FROM inventory WHERE 1=1'
    params = []
    
    if category_filter:
        query += ' AND category = ?'
        params.append(category_filter)
    
    if search:
        query += ' AND (item_code LIKE ? OR item_name LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])
    
    query += ' ORDER BY item_name'
    
    items = db.execute(query, params).fetchall()
    categories = db.execute('SELECT DISTINCT category FROM inventory ORDER BY category').fetchall()
    
    db.close()
    return render_template('inventory.html', items=items, categories=categories)

@app.route('/inventory/add', methods=['POST'])
@login_required
def add_inventory():
    item_code = request.form.get('item_code', '').strip().upper()
    item_name = request.form.get('item_name', '').strip()
    category = request.form.get('category', '').strip()
    unit = request.form.get('unit', '').strip()
    min_stock_level = float(request.form.get('min_stock_level', 10))
    unit_price = float(request.form.get('unit_price', 0))
    location = request.form.get('location', '').strip()
    
    # Validation
    if not all([item_code, item_name, category, unit]):
        flash('Please fill in all required fields.', 'error')
        return redirect(url_for('inventory'))
    
    db = get_db()
    
    # Check for duplicate item code
    existing = db.execute('SELECT * FROM inventory WHERE item_code = ?', (item_code,)).fetchone()
    if existing:
        flash(f'Error: Item code "{item_code}" already exists! Please use a different code.', 'error')
        db.close()
        return redirect(url_for('inventory'))
    
    # Check for duplicate item name
    existing_name = db.execute('SELECT * FROM inventory WHERE LOWER(item_name) = LOWER(?)', (item_name,)).fetchone()
    if existing_name:
        flash(f'Warning: An item with similar name already exists (Code: {existing_name["item_code"]}). Please verify if this is a duplicate.', 'warning')
    
    try:
        db.execute('''INSERT INTO inventory 
            (item_code, item_name, category, unit, min_stock_level, unit_price, location) 
            VALUES (?, ?, ?, ?, ?, ?, ?)''',
            (item_code, item_name, category, unit, min_stock_level, unit_price, location))
        db.commit()
        
        log_activity(session['username'], 'ADD_ITEM', f'Added new item: {item_code} - {item_name}')
        flash(f'Item "{item_name}" added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Error: This item already exists in the system.', 'error')
    finally:
        db.close()
    
    return redirect(url_for('inventory'))

@app.route('/inventory/update/<item_code>', methods=['POST'])
@login_required
def update_inventory(item_code):
    unit_price = float(request.form.get('unit_price'))
    min_stock_level = float(request.form.get('min_stock_level'))
    location = request.form.get('location', '')
    
    db = get_db()
    db.execute('''UPDATE inventory 
        SET unit_price = ?, min_stock_level = ?, location = ?, last_updated = CURRENT_TIMESTAMP 
        WHERE item_code = ?''',
        (unit_price, min_stock_level, location, item_code))
    db.commit()
    db.close()
    
    log_activity(session['username'], 'UPDATE_ITEM', f'Updated item: {item_code}')
    flash('Item updated successfully!', 'success')
    return redirect(url_for('inventory'))

@app.route('/inventory/delete/<item_code>')
@login_required
@ceo_required
def delete_inventory(item_code):
    db = get_db()
    item = db.execute('SELECT * FROM inventory WHERE item_code = ?', (item_code,)).fetchone()
    
    if item:
        db.execute('DELETE FROM inventory WHERE item_code = ?', (item_code,))
        db.commit()
        log_activity(session['username'], 'DELETE_ITEM', f'Deleted item: {item_code} - {item["item_name"]}')
        flash(f'Item "{item["item_name"]}" deleted successfully!', 'success')
    else:
        flash('Item not found.', 'error')
    
    db.close()
    return redirect(url_for('inventory'))

@app.route('/stock-in')
@login_required
def stock_in():
    db = get_db()
    items = db.execute('SELECT * FROM inventory ORDER BY item_name').fetchall()
    
    date_filter = request.args.get('filter', 'all')
    query = 'SELECT * FROM stock_movements WHERE movement_type = "IN"'
    
    if date_filter == 'today':
        query += ' AND DATE(movement_date) = DATE("now")'
    elif date_filter == 'month':
        query += ' AND strftime("%Y-%m", movement_date) = strftime("%Y-%m", "now")'
    elif date_filter == 'year':
        query += ' AND strftime("%Y", movement_date) = strftime("%Y", "now")'
    
    query += ' ORDER BY movement_date DESC'
    recent = db.execute(query).fetchall()
    db.close()
    return render_template('stock_in.html', items=items, recent=recent, current_filter=date_filter)

@app.route('/stock-in/add', methods=['POST'])
@login_required
def add_stock_in():
    item_code = request.form.get('item_code')
    quantity = float(request.form.get('quantity'))
    
    if quantity <= 0:
        flash('Quantity must be greater than zero.', 'error')
        return redirect(url_for('stock_in'))
    
    db = get_db()
    item = db.execute('SELECT * FROM inventory WHERE item_code = ?', (item_code,)).fetchone()
    
    if not item:
        flash('Item not found.', 'error')
        db.close()
        return redirect(url_for('stock_in'))
    
    total_cost = quantity * item['unit_price']
    
    db.execute('''INSERT INTO stock_movements 
        (item_code, item_name, movement_type, quantity, unit_cost, reference_number, supplier, notes, performed_by) 
        VALUES (?, ?, "IN", ?, ?, ?, ?, ?, ?)''',
        (item_code, item['item_name'], quantity, item['unit_price'],
         request.form.get('reference_number', ''),
         request.form.get('supplier', ''),
         request.form.get('notes', ''),
         session['username']))
    
    db.execute('UPDATE inventory SET current_stock = current_stock + ?, last_updated = CURRENT_TIMESTAMP WHERE item_code = ?',
        (quantity, item_code))
    
    # Deduct from budget if CEO
    if session.get('role') == 'ceo':
        db.execute('''INSERT INTO budget 
            (transaction_type, amount, description, reference, performed_by) 
            VALUES (?, ?, ?, ?, ?)''',
            ('WITHDRAW', total_cost, 
             f'Stock In: {item["item_name"]} ({quantity} {item["unit"]})',
             request.form.get('reference_number', 'N/A'),
             session['username']))
    
    db.commit()
    db.close()
    
    log_activity(session['username'], 'STOCK_IN', f'{item["item_name"]} - Qty: {quantity}')
    flash(f'Received {quantity} {item["unit"]} of {item["item_name"]} successfully!', 'success')
    return redirect(url_for('stock_in'))

@app.route('/stock-out')
@login_required
def stock_out():
    db = get_db()
    items = db.execute('SELECT * FROM inventory WHERE current_stock > 0 ORDER BY item_name').fetchall()
    
    date_filter = request.args.get('filter', 'all')
    query = 'SELECT * FROM stock_movements WHERE movement_type = "OUT"'
    
    if date_filter == 'today':
        query += ' AND DATE(movement_date) = DATE("now")'
    elif date_filter == 'month':
        query += ' AND strftime("%Y-%m", movement_date) = strftime("%Y-%m", "now")'
    elif date_filter == 'year':
        query += ' AND strftime("%Y", movement_date) = strftime("%Y", "now")'
    
    query += ' ORDER BY movement_date DESC'
    recent = db.execute(query).fetchall()
    db.close()
    return render_template('stock_out.html', items=items, recent=recent, current_filter=date_filter)

@app.route('/stock-out/add', methods=['POST'])
@login_required
def add_stock_out():
    item_code = request.form.get('item_code')
    quantity = float(request.form.get('quantity'))
    
    if quantity <= 0:
        flash('Quantity must be greater than zero.', 'error')
        return redirect(url_for('stock_out'))
    
    db = get_db()
    item = db.execute('SELECT * FROM inventory WHERE item_code = ?', (item_code,)).fetchone()
    
    if not item:
        flash('Item not found.', 'error')
        db.close()
        return redirect(url_for('stock_out'))
    
    if item['current_stock'] < quantity:
        flash(f'Insufficient stock! Available: {item["current_stock"]} {item["unit"]}', 'error')
        db.close()
        return redirect(url_for('stock_out'))
    
    db.execute('''INSERT INTO stock_movements 
        (item_code, item_name, movement_type, quantity, project_site, requested_by, notes, performed_by) 
        VALUES (?, ?, "OUT", ?, ?, ?, ?, ?)''',
        (item_code, item['item_name'], quantity,
         request.form.get('project_site', ''),
         request.form.get('requested_by', ''),
         request.form.get('notes', ''),
         session['username']))
    
    db.execute('UPDATE inventory SET current_stock = current_stock - ?, last_updated = CURRENT_TIMESTAMP WHERE item_code = ?',
        (quantity, item_code))
    
    db.commit()
    db.close()
    
    log_activity(session['username'], 'STOCK_OUT', f'{item["item_name"]} - Qty: {quantity}')
    flash(f'Released {quantity} {item["unit"]} of {item["item_name"]} successfully!', 'success')
    return redirect(url_for('stock_out'))

@app.route('/reports')
@login_required
def reports():
    db = get_db()
    
    date_filter = request.args.get('filter', 'all')
    date_condition = ''
    
    if date_filter == 'today':
        date_condition = ' WHERE DATE(movement_date) = DATE("now")'
    elif date_filter == 'month':
        date_condition = ' WHERE strftime("%Y-%m", movement_date) = strftime("%Y-%m", "now")'
    elif date_filter == 'year':
        date_condition = ' WHERE strftime("%Y", movement_date) = strftime("%Y", "now")'
    
    category_summary = db.execute('''
        SELECT category, COUNT(*) as items, SUM(current_stock * unit_price) as value
        FROM inventory GROUP BY category ORDER BY value DESC
    ''').fetchall()
    
    top_movements = db.execute(f'''
        SELECT item_name,
            SUM(CASE WHEN movement_type = "IN" THEN quantity ELSE 0 END) as total_in,
            SUM(CASE WHEN movement_type = "OUT" THEN quantity ELSE 0 END) as total_out
        FROM stock_movements{date_condition}
        GROUP BY item_name ORDER BY (total_in + total_out) DESC LIMIT 10
    ''').fetchall()
    
    db.close()
    return render_template('reports.html', category_summary=category_summary, 
                         top_movements=top_movements, current_filter=date_filter)

@app.route('/budget')
@login_required
@ceo_required
def budget():
    db = get_db()
    
    deposits = db.execute('SELECT COALESCE(SUM(amount), 0) as total FROM budget WHERE transaction_type = "DEPOSIT"').fetchone()['total']
    withdrawals = db.execute('SELECT COALESCE(SUM(amount), 0) as total FROM budget WHERE transaction_type = "WITHDRAW"').fetchone()['total']
    current_balance = deposits - withdrawals
    
    date_filter = request.args.get('filter', 'all')
    query = 'SELECT * FROM budget'
    
    if date_filter == 'today':
        query += ' WHERE DATE(transaction_date) = DATE("now")'
    elif date_filter == 'month':
        query += ' WHERE strftime("%Y-%m", transaction_date) = strftime("%Y-%m", "now")'
    elif date_filter == 'year':
        query += ' WHERE strftime("%Y", transaction_date) = strftime("%Y", "now")'
    
    query += ' ORDER BY transaction_date DESC'
    transactions = db.execute(query).fetchall()
    
    db.close()
    return render_template('budget.html', 
                         current_balance=current_balance,
                         total_deposits=deposits,
                         total_withdrawals=withdrawals,
                         transactions=transactions,
                         current_filter=date_filter)

@app.route('/budget/add', methods=['POST'])
@login_required
@ceo_required
def add_budget_transaction():
    transaction_type = request.form.get('transaction_type')
    amount = float(request.form.get('amount'))
    description = request.form.get('description', '')
    reference = request.form.get('reference', '')
    
    if amount <= 0:
        flash('Amount must be greater than zero.', 'error')
        return redirect(url_for('budget'))
    
    db = get_db()
    db.execute('''INSERT INTO budget 
        (transaction_type, amount, description, reference, performed_by) 
        VALUES (?, ?, ?, ?, ?)''',
        (transaction_type, amount, description, reference, session['username']))
    db.commit()
    db.close()
    
    log_activity(session['username'], 'BUDGET_TRANSACTION', f'{transaction_type}: ₱{amount:.2f}')
    flash(f'{transaction_type.capitalize()}: ₱{amount:.2f} recorded successfully!', 'success')
    return redirect(url_for('budget'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)

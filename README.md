# AMIGA OS Construction Inventory Management System

A professional, modern inventory management system designed specifically for construction companies.

## 🎯 Features

### ✨ New Improvements

1. **Professional UI/UX**
   - Modern gradient splash screen with animations
   - Sleek login page with role-based quick access
   - Improved dashboard with better visualization
   - Responsive design for mobile and desktop

2. **Role-Based Access Control**
   - **CEO** - Full system access including budget management
   - **Foreman** - Stock management and inventory tracking
   - Quick login buttons for testing

3. **Enhanced Error Handling**
   - Duplicate item code detection
   - Duplicate item name warnings
   - Insufficient stock validation
   - Form validation on all inputs

4. **Better Security**
   - Session management
   - Role-based page restrictions
   - Activity logging for audit trail

5. **Professional Features**
   - Real-time stock tracking
   - Low stock alerts
   - Budget management (CEO only)
   - Comprehensive reporting
   - Print-friendly layouts

## 🚀 Installation

### Prerequisites
- Python 3.11 or higher
- pip (Python package installer)

### Local Development

1. **Extract the files**
   ```bash
   # All files should be in the same directory
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the system**
   - Open your browser
   - Go to: `http://localhost:5000`

## 👥 Default Login Credentials

### CEO Account
- **Username:** `ceo`
- **Password:** `ceo123`
- **Access:** Full system access including budget

### Foreman Account
- **Username:** `foreman`
- **Password:** `foreman123`
- **Access:** Stock management only

## 📁 Project Structure

```
amiga-os-inventory/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── runtime.txt           # Python version for deployment
├── Procfile              # Heroku deployment config
├── .gitignore            # Git ignore rules
├── README.md             # This file
│
├── static/               # Static assets
│   ├── style.css        # Stylesheets
│   ├── script.js        # JavaScript files
│   └── logo.png         # Company logo
│
└── templates/            # HTML templates
    ├── base.html        # Base template
    ├── splash.html      # Landing page
    ├── login.html       # Login page
    ├── dashboard.html   # Main dashboard
    ├── inventory.html   # Inventory management
    ├── stock_in.html    # Stock receiving
    ├── stock_out.html   # Stock releases
    ├── reports.html     # Reports and analytics
    └── budget.html      # Budget management (CEO only)
```

## 🎨 Key Features Explained

### 1. Duplicate Prevention
When adding new items:
- **Item Code Check:** System prevents duplicate item codes
- **Item Name Warning:** Warns if similar name already exists
- Both checks help prevent inventory confusion

### 2. Role-Based Features

**CEO Can:**
- View and manage budget
- Add/Edit/Delete inventory items
- Approve all stock movements
- View comprehensive reports
- Access all system features

**Foreman Can:**
- Add/Edit inventory items (cannot delete)
- Record stock in/out movements
- View inventory status
- Generate reports

### 3. Stock Management
- **Stock In:** Record material receipts with supplier info
- **Stock Out:** Track material releases to project sites
- **Alerts:** Automatic low stock and out-of-stock warnings
- **History:** Complete movement history with filters

### 4. Budget Tracking (CEO Only)
- Track deposits and withdrawals
- Automatic budget deduction on stock purchases
- Transaction history with filtering
- Real-time balance calculation

## 🔧 Customization

### Change Login Credentials
Edit in `app.py`, find the `init_db()` function:
```python
db.execute("INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)",
          ('your_username', 'your_password', 'ceo', 'Your Name'))
```

### Add More Roles
Modify the users table and add role checks in routes.

### Customize Styling
Edit `static/style.css` for colors, fonts, and layout.

## 📱 Responsive Design

The system is fully responsive and works on:
- Desktop computers
- Tablets
- Mobile phones
- All modern browsers

## 🔒 Security Features

- Session-based authentication
- Role-based access control
- Activity logging for audit trail
- SQL injection protection
- CSRF protection (can be enhanced)

## 📊 Reports Available

1. **Inventory by Category:** Value analysis per category
2. **Stock Movements:** Track materials in/out
3. **Low Stock Alerts:** Identify items needing reorder
4. **Budget Reports:** Financial tracking (CEO only)

## 🌐 Deployment

### Deploy to Heroku

1. **Create Heroku account** at heroku.com

2. **Install Heroku CLI**

3. **Deploy:**
   ```bash
   heroku login
   heroku create your-app-name
   git init
   git add .
   git commit -m "Initial commit"
   git push heroku master
   ```

### Deploy to Railway/Render

Both platforms auto-detect Flask apps. Just connect your repository!

## ⚙️ Environment Variables

For production, set these environment variables:
- `SECRET_KEY` - Your secret key for sessions
- Any database URLs if using external DB

## 🐛 Troubleshooting

### Database Issues
If you get database errors:
```bash
# Delete the database file
rm inventory.db
# Restart the app (it will recreate the database)
python app.py
```

### Port Already in Use
Change the port in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
```

## 📝 Future Enhancements

Potential features to add:
- [ ] Email notifications for low stock
- [ ] Barcode scanning
- [ ] Export to Excel
- [ ] Advanced analytics and charts
- [ ] Multi-user chat/notifications
- [ ] Purchase order management
- [ ] Supplier management

## 🤝 Support

For issues or questions:
1. Check this README
2. Review the code comments
3. Test with default credentials first

## 📄 License

This project is for internal use by AMIGA OS Construction.

## 🎓 Developer Notes

Built with:
- **Flask** - Web framework
- **SQLite** - Database
- **Bootstrap Icons** (FontAwesome) - Icons
- **Vanilla JavaScript** - Frontend interactivity
- **CSS3** - Modern styling with gradients and animations

---

**Version:** 2.0  
**Last Updated:** February 2024  
**Developed for:** AMIGA OS Construction

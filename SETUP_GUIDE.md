# 🎯 Website Setup Complete!

## What I've Built

A **simple, functional Rare Books Marketplace website** using Flask & SQLite that perfectly mirrors your database schema.

---

## 📁 Project Location
```
c:\Users\Debidutta\Documents\dbms_proj_test\website\
```

---

## 🚀 How to Run

### Option 1: Windows Batch File (Easiest)
Double-click: `run.bat`

### Option 2: Manual Command
```powershell
cd c:\Users\Debidutta\Documents\dbms_proj_test\website
pip install -r requirements.txt
python app.py
```

Then open: **http://localhost:5000**

---

## 🔑 Demo Login

```
Email: alice@example.com
Password: password
```

Or register a new account!

---

## 📋 Features Implemented

### ✅ Core Pages
| Page | URL | Features |
|------|-----|----------|
| **Home** | `/` | View active auctions, marketplace info |
| **Browse** | `/books` | Search & filter books by title/author/genre |
| **Dashboard** | `/dashboard` | Manage books, bids, sales history |
| **Auction Detail** | `/auction/<id>` | View book details, place bids, see bid history |
| **Register** | `/register` | Create new user account |
| **Login** | `/login` | User authentication |

### ✅ Functionality
- **User Registration** - Create buyer/seller/both accounts
- **Authentication** - Secure login with password hashing
- **Auction Bidding** - Place bids with real-time validation
- **Book Listings** - Sellers can list books with auction setup
- **Search & Filter** - Find books by title, author, genre
- **Dashboard** - Personal hub showing books, bids, sales
- **Bid History** - See who bid what and when
- **Seller Management** - Track your listings and sales

---

## 🗄️ Database Schema Implemented

All 7 tables from your original design:

```
"USER"
├── user_id, name, email, password_hash, phone, role, created_at

ADMIN
├── admin_id, name, email, role, is_active

BOOK
├── book_id, title, author, condition, genre, est_value, owner_id

AUCTION
├── auction_id, book_id, starting_bid, start_date, end_date

BID
├── bid_id, auction_id, buyer_id, bid_amount, bid_time

TRANSACTIONS
├── trans_id, book_id, buyer_id, seller_id, amount

EXCHANGE
├── exchg_id, initiator_id, receiver_id, book1_id, book2_id
```

---

## 👥 Pre-seeded Users

| User | Email | Role | Password |
|------|-------|------|----------|
| Alice Seller | alice@example.com | SELLER | password |
| Bob Buyer | bob@example.com | BUYER | password |
| Carol Both | carol@example.com | BOTH | password |

---

## 🎨 Design

- **Simple & Clean GUI** - Easy to navigate
- **Responsive** - Works on desktop & mobile
- **Color Scheme** - Professional blue/gray palette
- **Fast Load Times** - Minimal styling, no external CDN

---

## 📦 Project Structure

```
website/
├── app.py                    # Main Flask app (580+ lines)
├── requirements.txt          # Dependencies
├── run.bat                   # Quick start script
├── README.md                 # Full documentation
├── SETUP_GUIDE.md            # This file
├── static/
│   └── style.css             # All styling (simple & clean)
└── templates/
    ├── base.html             # Base layout with navbar
    ├── index.html            # Home/auctions
    ├── login.html            # Login form
    ├── register.html         # Registration form
    ├── dashboard.html        # User dashboard + list books modal
    ├── auction_detail.html   # Auction details & bidding
    └── browse_books.html     # Book search & browse
```

---

## 🔧 What's Included

✅ **Complete Flask Backend**
- User authentication with secure passwords
- RESTful API endpoints for bidding and listing
- Database operations with proper validation
- Session management

✅ **7 HTML Templates**
- Base template with responsive navbar
- Authentication pages (login/register)
- Home page with auction feed
- Book browsing with search/filter
- User dashboard with multiple sections
- Detailed auction views with bid placement
- Modal for listing new books

✅ **Professional CSS**
- Clean, minimal design
- Grid-based layouts
- Hover effects and transitions
- Mobile responsive
- Form styling and validation feedback

✅ **Pre-populated Database**
- 3 users with different roles
- 3 sample books
- 2 active auctions
- 3 sample bids
- All relationships intact

---

## 🎯 Quick Test Steps

1. **Run the app** → `python app.py`
2. **Login** → alice@example.com / password
3. **View auctions** → Go to Home page
4. **Place a bid** → Click on any auction → Enter bid amount
5. **List a book** → Dashboard → "+ List New Book"
6. **Search books** → Browse page → Filter by genre or search text

---

## 💡 Tech Stack Chosen

- **Flask** - Lightweight, easy to understand
- **SQLite** - No setup needed, perfect for demos
- **Vanilla JS** - No heavy frameworks, just simple interactions
- **CSS Grid** - Modern, responsive layouts
- **Werkzeug** - Built-in security (password hashing)

---

## 📝 Notes

- Database auto-creates on first run
- All data stored locally in `books_marketplace.db`
- No external APIs required
- Works offline
- Easy to switch to PostgreSQL later if needed

---

## 🚀 Next Steps (Optional Enhancements)

1. Switch to PostgreSQL for production
2. Add email notifications
3. Implement payment gateway
4. Add user ratings/reviews
5. Create admin panel
6. Add book image uploads
7. Real-time notifications with WebSockets
8. Full exchange system implementation

---

## ❓ Troubleshooting

**Port 5000 already in use?**
```powershell
# Change this line in app.py from:
app.run(debug=True)
# To:
app.run(debug=True, port=5001)
```

**Module not found?**
```powershell
pip install -r requirements.txt --upgrade
```

**Database issues?**
```powershell
# Delete the database file to reset
Remove-Item books_marketplace.db
# Run again - it will recreate with seed data
python app.py
```

---

## ✨ You're All Set!

Everything is ready to go. Just run `run.bat` or execute the Python command and start exploring the marketplace!

**Happy bidding! 📚✨**

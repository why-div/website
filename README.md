# 📚 Rare Books Marketplace Website

A simple Flask-based web application for a rare books marketplace that mirrors your database design.

## Features

✅ **User Authentication** - Register and login as buyers/sellers
✅ **Auction System** - View active auctions and place bids
✅ **Dashboard** - Manage your books, bids, and sales
✅ **Book Listings** - Browse and search for books by title, author, or genre
✅ **Auction Details** - See bid history and auction information
✅ **List Books** - Sellers can list new books for auction

## Dataset Overview

This marketplace manages:
- **Users**: Buyers, sellers, and those with both roles
- **Books**: Rare books with condition, genre, and estimated value
- **Auctions**: Time-based auctions for books
- **Bids**: Competitive bidding on auctions
- **Transactions**: Records of completed sales
- **Exchanges**: Book exchange proposals

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The app will start on `http://localhost:5000`

### 3. Login with Demo Credentials

```
Email: alice@example.com
Password: password
```

Or register a new account!

## Available Users (Pre-seeded)

1. **Alice Seller** (alice@example.com)
   - 3 rare books listed
   - Role: SELLER

2. **Bob Buyer** (bob@example.com)
   - Active bidder
   - Role: BUYER

3. **Carol Both** (carol@example.com)
   - Both buyer and seller
   - Role: BOTH

## Project Structure

```
website/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── books_marketplace.db  # SQLite database (auto-generated)
├── static/
│   └── style.css         # Simple, clean styling
└── templates/
    ├── base.html         # Base template with navbar
    ├── index.html        # Home page with auctions
    ├── login.html        # Login page
    ├── register.html     # Registration page
    ├── dashboard.html    # User dashboard
    ├── auction_detail.html # Auction details & bidding
    └── browse_books.html # Browse all books
```

## Pages

- **Home** (`/`) - Active auctions feed
- **Browse** (`/books`) - Search and filter books
- **Dashboard** (`/dashboard`) - Manage your books and bids
- **Auction Detail** (`/auction/<id>`) - Place bids on specific books
- **Login** (`/login`) - User authentication
- **Register** (`/register`) - Create new account

## Database

- **SQLite** database automatically created on first run
- Pre-populated with sample users, books, and auctions
- All relationships enforced with foreign keys

## Key Functionalities

### Browse & Search
- Search books by title or author
- Filter by genre
- View all book details

### Bidding
- Place bids on active auctions
- Automatic validation (bid must exceed current highest)
- Real-time bid history

### Seller Features
- List new books for auction
- Set starting bid and auction duration
- View sales history

### Buyer Features
- Place bids on books
- Track bid history
- View completed purchases

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite3
- **Frontend**: HTML, CSS, JavaScript
- **Security**: Password hashing with Werkzeug

## Notes

- The database resets each time `init_db()` is called
- For production, switch to PostgreSQL or MySQL
- Add email verification for real deployments
- Implement payment processing for actual transactions
- Simple CSS makes it easy to customize

## Future Enhancements

- Real payment gateway integration
- Email notifications
- User profiles & ratings
- Book exchange system fully implemented
- Admin panel for moderation
- Search with advanced filters
- Real-time notifications
- File uploads for book images

---

Enjoy bidding on rare books! 📚✨

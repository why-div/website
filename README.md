# Rare Books Marketplace

A full-stack marketplace web app for buying, auctioning, and exchanging rare books — built with Flask and SQLite, featuring a real-time analytics dashboard powered by advanced SQL.

Live demo: https://rare-books-marketplace.onrender.com

Note: the app is hosted on Render's free tier, which sleeps after periods of inactivity. The first load after a while may take 30-50 seconds while the server wakes up.

---

## Overview

This started as a relational database design project — schema, triggers, and stored procedures written in Oracle PL/SQL — and evolved into a working web application. The result is a marketplace where users list rare books, run timed auctions, place competitive bids, or propose direct book-for-book exchanges, with an admin-facing analytics suite built on window functions and correlated subqueries.

## Features

- User accounts — register as a buyer, seller, or both
- Auctions — time-boxed listings with live bid validation (bids must beat the current highest)
- Book exchanges — propose, accept, or reject direct trades with other users
- Buyer/seller dashboard — track your listings, bids placed, and completed sales
- Search and browse — filter the catalog by title, author, or genre
- Admin panel — manage users, books, auctions, transactions, and exchanges
- Audit log — real-time feed of key marketplace actions
- Analytics dashboard — seller performance, buyer win rates, genre trends, and unsold-inventory reports

## Analytics Highlights

The `/analytics` suite is the most technically involved part of the project. It is built on SQL using:

- Window functions (`ROW_NUMBER`, `RANK`) for seller leaderboards and price-variance scoring
- Correlated subqueries to identify books with strong bidding interest that never sold
- Multi-dimensional scoring combining sales, bids, wins, and exchange activity into a single engagement score per user

## Tech Stack

| Layer | Tech |
|---|---|
| Backend | Python, Flask |
| Database | SQLite3 |
| Auth | Werkzeug password hashing, Flask sessions |
| Frontend | HTML, CSS, JavaScript (Jinja2 templates) |
| Deployment | Gunicorn, Render |

## Getting Started

### 1. Clone and set up a virtual environment

```bash
git clone https://github.com/why-div/website.git
cd website
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
python app.py
```

### 4. Log in with a demo account

| Role | Email | Password |
|---|---|---|
| Seller | alice@example.com | password |
| Buyer | bob@example.com | password |
| Both | carol@example.com | password |

Or register your own account from the app.
## Database Design

Six core tables — user, book, auction, bid, transactions, exchange — with enforced foreign key relationships. On auction finalization, ownership transfers and a transaction record is created; on exchange acceptance, both books' ownership swaps atomically.

The repository also includes the original Oracle PL/SQL schema, triggers, and stored procedures (`00_create_schema.sql`, `01_constraint_trigger.sql`) that this app's logic is adapted from, kept for reference on the underlying database design.

## Roadmap

- Payment gateway integration
- Email notifications for bids and exchanges
- User profiles and ratings
- Book cover image uploads
- Advanced search filters

---

Built as a database systems project. Feedback welcome via issues or pull requests.

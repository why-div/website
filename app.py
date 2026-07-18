from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import sqlite3
import os
from functools import wraps
import json

app = Flask(__name__)
app.secret_key = 'your-secret-key-here'
DATABASE = 'books_marketplace.db'
AUDIT_LOG = []  # In-memory audit log for real-time updates

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema"""
    db = get_db()
    db.executescript('''
        DROP TABLE IF EXISTS exchange;
        DROP TABLE IF EXISTS transactions;
        DROP TABLE IF EXISTS bid;
        DROP TABLE IF EXISTS auction;
        DROP TABLE IF EXISTS book;
        DROP TABLE IF EXISTS admin;
        DROP TABLE IF EXISTS "user";
        
        CREATE TABLE "user" (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password_hash TEXT,
            role TEXT DEFAULT 'BOTH',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE admin (
            admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT,
            role TEXT DEFAULT 'MODERATOR',
            is_active TEXT DEFAULT 'Y',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE book (
            book_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT,
            "condition" TEXT,
            genre TEXT,
            est_value REAL,
            owner_id INTEGER NOT NULL,
            is_listed TEXT DEFAULT 'Y',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (owner_id) REFERENCES "user"(user_id)
        );
        
        CREATE TABLE auction (
            auction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER UNIQUE NOT NULL,
            starting_bid REAL NOT NULL,
            start_date TIMESTAMP NOT NULL,
            end_date TIMESTAMP NOT NULL,
            is_finalized TEXT DEFAULT 'N',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (book_id) REFERENCES book(book_id)
        );
        
        CREATE TABLE bid (
            bid_id INTEGER PRIMARY KEY AUTOINCREMENT,
            auction_id INTEGER NOT NULL,
            buyer_id INTEGER NOT NULL,
            bid_amount REAL NOT NULL,
            bid_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (auction_id) REFERENCES auction(auction_id),
            FOREIGN KEY (buyer_id) REFERENCES "user"(user_id)
        );
        
        CREATE TABLE transactions (
            trans_id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER,
            buyer_id INTEGER,
            seller_id INTEGER,
            bid_id INTEGER,
            trans_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            amount REAL NOT NULL,
            payment_status TEXT DEFAULT 'COMPLETED',
            FOREIGN KEY (book_id) REFERENCES book(book_id),
            FOREIGN KEY (buyer_id) REFERENCES "user"(user_id),
            FOREIGN KEY (seller_id) REFERENCES "user"(user_id),
            FOREIGN KEY (bid_id) REFERENCES bid(bid_id)
        );
        
        CREATE TABLE exchange (
            exchg_id INTEGER PRIMARY KEY AUTOINCREMENT,
            initiator_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            book1_id INTEGER NOT NULL,
            book2_id INTEGER NOT NULL,
            status TEXT DEFAULT 'PENDING',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (initiator_id) REFERENCES "user"(user_id),
            FOREIGN KEY (receiver_id) REFERENCES "user"(user_id),
            FOREIGN KEY (book1_id) REFERENCES book(book_id),
            FOREIGN KEY (book2_id) REFERENCES book(book_id)
        );
    ''')
    
    # Seed data - Users
    db.execute('''INSERT INTO "user" (name, address, email, phone, password_hash, role)
                  VALUES (?, ?, ?, ?, ?, ?)''',
               ('Alice Seller', '123 Old St', 'alice@example.com', '9000000001', 
                generate_password_hash('password'), 'SELLER'))
    
    db.execute('''INSERT INTO "user" (name, address, email, phone, password_hash, role)
                  VALUES (?, ?, ?, ?, ?, ?)''',
               ('Bob Buyer', '456 New Ave', 'bob@example.com', '9000000002',
                generate_password_hash('password'), 'BUYER'))
    
    db.execute('''INSERT INTO "user" (name, address, email, phone, password_hash, role)
                  VALUES (?, ?, ?, ?, ?, ?)''',
               ('Carol Both', '789 Market Rd', 'carol@example.com', '9000000003',
                generate_password_hash('password'), 'BOTH'))
    
    # Seed data - Admin
    db.execute('''INSERT INTO admin (name, email, password_hash, role, is_active)
                  VALUES (?, ?, ?, ?, ?)''',
               ('Admin User', 'admin@example.com', generate_password_hash('admin123'), 'SUPER', 'Y'))
    
    # Add books
    db.execute('''INSERT INTO book (title, author, "condition", genre, est_value, owner_id)
                  VALUES (?, ?, ?, ?, ?, ?)''',
               ('Rare Book A', 'Author A', 'VERY_GOOD', 'History', 2500, 1))
    
    db.execute('''INSERT INTO book (title, author, "condition", genre, est_value, owner_id)
                  VALUES (?, ?, ?, ?, ?, ?)''',
               ('Rare Book B', 'Author B', 'GOOD', 'Literature', 1200, 1))
    
    db.execute('''INSERT INTO book (title, author, "condition", genre, est_value, owner_id)
                  VALUES (?, ?, ?, ?, ?, ?)''',
               ('Rare Book C', 'Author C', 'FAIR', 'Science', 800, 3))
    
    # Add auctions
    now = datetime.now()
    db.execute('''INSERT INTO auction (book_id, starting_bid, start_date, end_date)
                  VALUES (?, ?, ?, ?)''',
               (1, 500, now - timedelta(days=1), now + timedelta(days=7)))
    
    db.execute('''INSERT INTO auction (book_id, starting_bid, start_date, end_date)
                  VALUES (?, ?, ?, ?)''',
               (2, 300, now - timedelta(days=2), now + timedelta(days=3)))
    
    # Add bids
    db.execute('''INSERT INTO bid (auction_id, buyer_id, bid_amount)
                  VALUES (?, ?, ?)''', (1, 2, 600))
    db.execute('''INSERT INTO bid (auction_id, buyer_id, bid_amount)
                  VALUES (?, ?, ?)''', (1, 3, 700))
    db.execute('''INSERT INTO bid (auction_id, buyer_id, bid_amount)
                  VALUES (?, ?, ?)''', (2, 3, 350))
    
    db.commit()
    db.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def inject_user():
    """Make user variable available in all templates"""
    return {'user': session.get('user_id')}

def log_action(action, details):
    """Log database actions for admin monitoring"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    AUDIT_LOG.append({
        'timestamp': timestamp,
        'action': action,
        'details': details
    })
    # Keep only last 100 actions
    if len(AUDIT_LOG) > 100:
        AUDIT_LOG.pop(0)

@app.route('/')
def index():
    db = get_db()
    
    # Get active auctions
    now = datetime.now().isoformat()
    auctions = db.execute('''
        SELECT a.auction_id, b.title, b.author, b.book_id, a.starting_bid, a.end_date,
               COUNT(bd.bid_id) as bid_count, MAX(bd.bid_amount) as highest_bid
        FROM auction a
        JOIN book b ON a.book_id = b.book_id
        LEFT JOIN bid bd ON a.auction_id = bd.auction_id
        WHERE a.end_date > ?
        GROUP BY a.auction_id
        ORDER BY a.end_date ASC
    ''', (now,)).fetchall()
    
    db.close()
    return render_template('index.html', auctions=auctions, user=session.get('user_id'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role', 'BOTH')
        
        db = get_db()
        error = None
        
        if not name or not email or not password:
            error = 'All fields are required.'
        
        try:
            db.execute('''INSERT INTO "user" (name, email, password_hash, role)
                         VALUES (?, ?, ?, ?)''',
                      (name, email, generate_password_hash(password), role))
            db.commit()
        except db.IntegrityError:
            error = 'Email already registered.'
        finally:
            db.close()
        
        if error is None:
            return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        user = db.execute('''SELECT user_id, name, email, password_hash FROM "user" WHERE email = ?''',
                         (email,)).fetchone()
        db.close()
        
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['user_id']
            session['name'] = user['name']
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    db = get_db()
    user_id = session['user_id']
    
    # User's books with auction information
    books = db.execute('''
        SELECT b.*, a.auction_id 
        FROM book b 
        LEFT JOIN auction a ON b.book_id = a.book_id 
        WHERE b.owner_id = ?
    ''', (user_id,)).fetchall()
    
    # User's bids
    bids = db.execute('''
        SELECT bd.bid_id, bd.bid_amount, bd.bid_time, b.title, a.end_date
        FROM bid bd
        JOIN auction a ON bd.auction_id = a.auction_id
        JOIN book b ON a.book_id = b.book_id
        WHERE bd.buyer_id = ?
        ORDER BY bd.bid_time DESC
    ''', (user_id,)).fetchall()
    
    # User's sales
    sales = db.execute('''
        SELECT t.trans_id, t.amount, t.trans_date, b.title, u.name
        FROM transactions t
        JOIN book b ON t.book_id = b.book_id
        JOIN "user" u ON t.buyer_id = u.user_id
        WHERE t.seller_id = ?
    ''', (user_id,)).fetchall()
    
    db.close()
    return render_template('dashboard.html', books=books, bids=bids, sales=sales)

@app.route('/auction/<int:auction_id>')
def view_auction(auction_id):
    db = get_db()
    auction = db.execute('''
        SELECT a.*, b.*, u.name as owner_name
        FROM auction a
        JOIN book b ON a.book_id = b.book_id
        JOIN "user" u ON b.owner_id = u.user_id
        WHERE a.auction_id = ?
    ''', (auction_id,)).fetchone()
    
    bids = db.execute('''
        SELECT bd.bid_id, bd.bid_amount, bd.bid_time, u.name
        FROM bid bd
        JOIN "user" u ON bd.buyer_id = u.user_id
        WHERE bd.auction_id = ?
        ORDER BY bd.bid_amount DESC
    ''', (auction_id,)).fetchall()
    
    db.close()
    
    if not auction:
        return "Auction not found", 404
    
    return render_template('auction_detail.html', auction=auction, bids=bids, user=session.get('user_id'))

@app.route('/api/place-bid', methods=['POST'])
@login_required
def place_bid():
    data = request.json
    auction_id = data.get('auction_id')
    bid_amount = data.get('bid_amount')
    buyer_id = session['user_id']
    
    db = get_db()
    
    # Check if bid is valid
    auction = db.execute('''SELECT * FROM auction WHERE auction_id = ?''', (auction_id,)).fetchone()
    
    if not auction:
        return jsonify({'error': 'Auction not found'}), 404
    
    # Get highest bid
    highest_bid = db.execute('''SELECT MAX(bid_amount) as max_bid FROM bid WHERE auction_id = ?''',
                            (auction_id,)).fetchone()
    
    min_bid = max(auction['starting_bid'], (highest_bid['max_bid'] or 0) + 1)
    
    if float(bid_amount) < min_bid:
        return jsonify({'error': f'Bid must be at least {min_bid}'}), 400
    
    try:
        db.execute('''INSERT INTO bid (auction_id, buyer_id, bid_amount) VALUES (?, ?, ?)''',
                  (auction_id, buyer_id, bid_amount))
        db.commit()
        log_action('BID_PLACED', f'User {buyer_id} placed bid of ${bid_amount} on auction {auction_id}')
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/list-book', methods=['POST'])
@login_required
def list_book():
    data = request.json
    title = data.get('title')
    author = data.get('author')
    condition = data.get('condition')
    genre = data.get('genre')
    est_value = data.get('est_value')
    
    db = get_db()
    
    try:
        # Insert book without creating auction
        cursor = db.cursor()
        cursor.execute('''INSERT INTO book (title, author, "condition", genre, est_value, owner_id)
                         VALUES (?, ?, ?, ?, ?, ?)''',
                      (title, author, condition, genre, est_value, session['user_id']))
        book_id = cursor.lastrowid
        
        db.commit()
        log_action('BOOK_ADDED', f'User {session["user_id"]} added book "{title}" to library')
        return jsonify({'success': True, 'book_id': book_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/create-auction', methods=['POST'])
@login_required
def create_auction():
    """Create an auction for an existing book"""
    data = request.json
    book_id = data.get('book_id')
    starting_bid = data.get('starting_bid')
    start_date_str = data.get('start_date')  # Format: YYYY-MM-DD HH:MM
    duration_hours = int(data.get('duration_hours', 168))  # Default 7 days = 168 hours
    
    db = get_db()
    
    try:
        # Verify book exists and belongs to current user
        book = db.execute('SELECT * FROM book WHERE book_id = ? AND owner_id = ?', 
                         (book_id, session['user_id'])).fetchone()
        
        if not book:
            return jsonify({'error': 'Book not found or does not belong to you'}), 404
        
        # Check if auction already exists for this book
        existing_auction = db.execute('SELECT * FROM auction WHERE book_id = ?', (book_id,)).fetchone()
        if existing_auction:
            return jsonify({'error': 'This book already has an auction'}), 400
        
        # Parse start date
        start_dt = datetime.strptime(start_date_str, '%Y-%m-%d %H:%M')
        end_dt = start_dt + timedelta(hours=duration_hours)
        
        # Create auction
        cursor = db.cursor()
        cursor.execute('''INSERT INTO auction (book_id, starting_bid, start_date, end_date)
                         VALUES (?, ?, ?, ?)''',
                      (book_id, starting_bid, start_dt, end_dt))
        
        db.commit()
        # Safely log the action
        try:
            book_title = book['title'] if 'title' in book.keys() else f"Book #{book_id}"
            log_action('AUCTION_CREATED', f'User {session["user_id"]} created auction for book "{book_title}" starting bid ${starting_bid}')
        except Exception as log_error:
            print(f"Warning: Could not log auction creation: {log_error}")
        
        return jsonify({'success': True, 'auction_id': cursor.lastrowid})
    except ValueError:
        return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD HH:MM'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/cancel-auction', methods=['POST'])
@login_required
def cancel_auction():
    """Cancel an auction (seller only)"""
    data = request.json
    auction_id = data.get('auction_id')
    
    db = get_db()
    
    try:
        # Get auction details
        auction = db.execute('''
            SELECT a.*, b.owner_id 
            FROM auction a 
            JOIN book b ON a.book_id = b.book_id 
            WHERE a.auction_id = ?
        ''', (auction_id,)).fetchone()
        
        if not auction:
            return jsonify({'error': 'Auction not found'}), 404
        
        # Verify current user is the seller
        if auction['owner_id'] != session['user_id']:
            return jsonify({'error': 'You can only cancel your own auctions'}), 403
        
        # Check if auction has bids
        bid_count = db.execute('SELECT COUNT(*) as count FROM bid WHERE auction_id = ?', 
                              (auction_id,)).fetchone()['count']
        
        if bid_count > 0:
            return jsonify({'error': 'Cannot cancel auction with existing bids'}), 400
        
        # Delete the auction
        db.execute('DELETE FROM auction WHERE auction_id = ?', (auction_id,))
        db.commit()
        
        log_action('AUCTION_CANCELLED', f'User {session["user_id"]} cancelled auction #{auction_id}')
        return jsonify({'success': True, 'message': 'Auction cancelled successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/book-auction/<int:book_id>')
def api_book_auction(book_id):
    """Get auction ID for a book"""
    db = get_db()
    auction = db.execute('SELECT auction_id FROM auction WHERE book_id = ?', (book_id,)).fetchone()
    db.close()
    
    if auction:
        return jsonify({'auction_id': auction['auction_id']})
    else:
        return jsonify({'auction_id': None}), 404

@app.route('/api/user-books')
@login_required
def api_user_books():
    """Get current user's books and all other users with their books"""
    db = get_db()
    user_id = session['user_id']
    
    # Get current user's books
    my_books = db.execute('SELECT * FROM book WHERE owner_id = ?', (user_id,)).fetchall()
    
    # Get all other users with their books
    all_users = []
    users = db.execute('SELECT user_id, name FROM "user" WHERE user_id != ?', (user_id,)).fetchall()
    
    for user in users:
        user_dict = {
            'user_id': user['user_id'],
            'name': user['name'],
            'books': []
        }
        
        books = db.execute('SELECT book_id, title, author FROM book WHERE owner_id = ? AND is_listed = ?', 
                          (user['user_id'], 'Y')).fetchall()
        
        for book in books:
            user_dict['books'].append({
                'book_id': book['book_id'],
                'title': book['title'],
                'author': book['author']
            })
        
        if user_dict['books']:  # Only add users with books
            all_users.append(user_dict)
    
    db.close()
    
    return jsonify({
        'books': [dict(b) for b in my_books],
        'users': all_users
    })

@app.route('/books')
def browse_books():
    db = get_db()
    
    search = request.args.get('search', '')
    genre = request.args.get('genre', '')
    
    query = '''SELECT b.*, u.name as owner_name FROM book b JOIN "user" u ON b.owner_id = u.user_id WHERE 1=1'''
    params = []
    
    if search:
        query += ' AND (b.title LIKE ? OR b.author LIKE ?)'
        params.extend([f'%{search}%', f'%{search}%'])
    
    if genre:
        query += ' AND b.genre = ?'
        params.append(genre)
    
    books = db.execute(query, params).fetchall()
    
    # Get unique genres
    genres = db.execute('''SELECT DISTINCT genre FROM book WHERE genre IS NOT NULL''').fetchall()
    
    db.close()
    
    return render_template('browse_books.html', books=books, genres=genres, search=search, selected_genre=genre)

# ==================== ADMIN ROUTES ====================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        db = get_db()
        admin = db.execute('''SELECT admin_id, name, email, password_hash, is_active FROM admin WHERE email = ?''',
                          (email,)).fetchone()
        db.close()
        
        if admin and admin['is_active'] == 'Y' and check_password_hash(admin['password_hash'], password):
            session['admin_id'] = admin['admin_id']
            session['admin_name'] = admin['name']
            log_action('ADMIN_LOGIN', f'Admin {admin["name"]} logged in')
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='Invalid credentials or admin not active')
    
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    admin_name = session.get('admin_name', 'Unknown')
    log_action('ADMIN_LOGOUT', f'Admin {admin_name} logged out')
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    db = get_db()
    
    # Get statistics
    total_users = db.execute('SELECT COUNT(*) as count FROM "user"').fetchone()['count']
    total_books = db.execute('SELECT COUNT(*) as count FROM book').fetchone()['count']
    total_auctions = db.execute('SELECT COUNT(*) as count FROM auction').fetchone()['count']
    total_bids = db.execute('SELECT COUNT(*) as count FROM bid').fetchone()['count']
    total_transactions = db.execute('SELECT COUNT(*) as count FROM transactions').fetchone()['count']
    total_exchanges = db.execute('SELECT COUNT(*) as count FROM exchange').fetchone()['count']
    
    # Get recent users
    recent_users = db.execute('''SELECT user_id, name, email, role, created_at FROM "user" 
                                 ORDER BY created_at DESC LIMIT 5''').fetchall()
    
    # Get recent books
    recent_books = db.execute('''SELECT b.book_id, b.title, b.author, b.est_value, u.name as owner_name, b.created_at
                                 FROM book b JOIN "user" u ON b.owner_id = u.user_id
                                 ORDER BY b.created_at DESC LIMIT 5''').fetchall()
    
    # Get active auctions
    now = datetime.now().isoformat()
    active_auctions = db.execute('''SELECT a.auction_id, b.title, b.author, a.starting_bid, a.end_date,
                                     COUNT(bd.bid_id) as bid_count, MAX(bd.bid_amount) as highest_bid
                                     FROM auction a
                                     JOIN book b ON a.book_id = b.book_id
                                     LEFT JOIN bid bd ON a.auction_id = bd.auction_id
                                     WHERE a.end_date > ?
                                     GROUP BY a.auction_id
                                     ORDER BY a.end_date ASC LIMIT 5''', (now,)).fetchall()
    
    # Get top sellers
    top_sellers = db.execute('''SELECT u.user_id, u.name, COUNT(DISTINCT b.book_id) as books_sold, 
                               SUM(t.amount) as total_sales
                               FROM "user" u
                               LEFT JOIN book b ON u.user_id = b.owner_id
                               LEFT JOIN transactions t ON u.user_id = t.seller_id
                               GROUP BY u.user_id
                               ORDER BY total_sales DESC LIMIT 5''').fetchall()
    
    db.close()
    
    stats = {
        'total_users': total_users,
        'total_books': total_books,
        'total_auctions': total_auctions,
        'total_bids': total_bids,
        'total_transactions': total_transactions,
        'total_exchanges': total_exchanges
    }
    
    return render_template('admin_dashboard.html', stats=stats, recent_users=recent_users, 
                          recent_books=recent_books, active_auctions=active_auctions,
                          top_sellers=top_sellers, audit_log=AUDIT_LOG[::-1])

@app.route('/admin/users')
@admin_required
def admin_users():
    db = get_db()
    users = db.execute('SELECT * FROM "user" ORDER BY created_at DESC').fetchall()
    db.close()
    return render_template('admin_users.html', users=users)

@app.route('/admin/books')
@admin_required
def admin_books():
    db = get_db()
    books = db.execute('''SELECT b.*, u.name as owner_name FROM book b 
                         JOIN "user" u ON b.owner_id = u.user_id
                         ORDER BY b.created_at DESC''').fetchall()
    db.close()
    return render_template('admin_books.html', books=books)

@app.route('/admin/auctions')
@admin_required
def admin_auctions():
    db = get_db()
    auctions = db.execute('''SELECT a.auction_id, a.book_id, a.starting_bid, a.start_date, a.end_date, 
                                   a.is_finalized, b.title, COUNT(bd.bid_id) as bid_count, 
                                   MAX(bd.bid_amount) as highest_bid
                            FROM auction a
                            JOIN book b ON a.book_id = b.book_id
                            LEFT JOIN bid bd ON a.auction_id = bd.auction_id
                            GROUP BY a.auction_id
                            ORDER BY a.start_date DESC''').fetchall()
    db.close()
    return render_template('admin_auctions.html', auctions=auctions)

@app.route('/admin/transactions')
@admin_required
def admin_transactions():
    db = get_db()
    transactions = db.execute('''SELECT t.*, b.title, u1.name as buyer_name, u2.name as seller_name
                                FROM transactions t
                                LEFT JOIN book b ON t.book_id = b.book_id
                                LEFT JOIN "user" u1 ON t.buyer_id = u1.user_id
                                LEFT JOIN "user" u2 ON t.seller_id = u2.user_id
                                ORDER BY t.trans_date DESC''').fetchall()
    db.close()
    return render_template('admin_transactions.html', transactions=transactions)

# ==================== EXCHANGE ROUTES ====================

@app.route('/exchanges')
@login_required
def exchanges():
    """View exchange requests"""
    db = get_db()
    user_id = session['user_id']
    
    # Incoming exchange requests
    incoming = db.execute('''
        SELECT e.*, 
               u.name as initiator_name,
               b1.title as book1_title, b1.author as book1_author,
               b2.title as book2_title, b2.author as book2_author
        FROM exchange e
        JOIN "user" u ON e.initiator_id = u.user_id
        JOIN book b1 ON e.book1_id = b1.book_id
        JOIN book b2 ON e.book2_id = b2.book_id
        WHERE e.receiver_id = ? AND e.status = 'PENDING'
        ORDER BY e.created_at DESC
    ''', (user_id,)).fetchall()
    
    # Outgoing exchange requests
    outgoing = db.execute('''
        SELECT e.*, 
               u.name as receiver_name,
               b1.title as book1_title, b1.author as book1_author,
               b2.title as book2_title, b2.author as book2_author
        FROM exchange e
        JOIN "user" u ON e.receiver_id = u.user_id
        JOIN book b1 ON e.book1_id = b1.book_id
        JOIN book b2 ON e.book2_id = b2.book_id
        WHERE e.initiator_id = ? AND e.status = 'PENDING'
        ORDER BY e.created_at DESC
    ''', (user_id,)).fetchall()
    
    # Completed exchanges - get all exchanges for this user that are not pending
    completed = db.execute('''
        SELECT e.*, 
               CASE WHEN e.initiator_id = ? THEN u2.name ELSE u1.name END as other_user_name,
               b1.title as book1_title,
               b2.title as book2_title
        FROM exchange e
        JOIN "user" u1 ON e.initiator_id = u1.user_id
        JOIN "user" u2 ON e.receiver_id = u2.user_id
        JOIN book b1 ON e.book1_id = b1.book_id
        JOIN book b2 ON e.book2_id = b2.book_id
        WHERE (e.initiator_id = ? OR e.receiver_id = ?) AND e.status != 'PENDING'
        ORDER BY e.created_at DESC
    ''', (user_id, user_id, user_id)).fetchall()
    
    db.close()
    return render_template('exchanges.html', incoming=incoming, outgoing=outgoing, completed=completed)

@app.route('/exchange/propose', methods=['POST'])
@login_required
def propose_exchange():
    """Create new exchange request"""
    data = request.get_json()
    user_id = session['user_id']
    receiver_id = data.get('receiver_id')
    book1_id = data.get('book1_id')  # Initiator's book
    book2_id = data.get('book2_id')  # Receiver's book
    
    db = get_db()
    
    try:
        # Verify books exist and belong to correct users
        book1 = db.execute('SELECT * FROM book WHERE book_id = ? AND owner_id = ?', 
                          (book1_id, user_id)).fetchone()
        book2 = db.execute('SELECT * FROM book WHERE book_id = ? AND owner_id = ?', 
                          (book2_id, receiver_id)).fetchone()
        
        if not book1 or not book2:
            return jsonify({'success': False, 'message': 'Invalid books selected'}), 400
        
        # Check if either book has an active auction
        auction1 = db.execute('SELECT * FROM auction WHERE book_id = ?', (book1_id,)).fetchone()
        auction2 = db.execute('SELECT * FROM auction WHERE book_id = ?', (book2_id,)).fetchone()
        
        if auction1:
            return jsonify({'success': False, 'message': 'Your book has an active auction and cannot be exchanged'}), 400
        if auction2:
            return jsonify({'success': False, 'message': 'The other book has an active auction and cannot be exchanged'}), 400
        
        # Create exchange request
        db.execute('''INSERT INTO exchange (initiator_id, receiver_id, book1_id, book2_id, status)
                      VALUES (?, ?, ?, ?, 'PENDING')''',
                   (user_id, receiver_id, book1_id, book2_id))
        
        # Log action
        log_action('EXCHANGE_REQUEST', f'User {session["name"]} proposed exchange')
        
        db.commit()
        db.close()
        return jsonify({'success': True, 'message': 'Exchange request sent successfully'})
    except Exception as e:
        db.close()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/exchange/<int:exchange_id>/accept', methods=['POST'])
@login_required
def accept_exchange(exchange_id):
    """Accept exchange request"""
    db = get_db()
    user_id = session['user_id']
    
    try:
        exchange = db.execute('SELECT * FROM exchange WHERE exchg_id = ?', 
                             (exchange_id,)).fetchone()
        
        if not exchange:
            return jsonify({'success': False, 'message': 'Exchange not found'}), 404
        
        if exchange['receiver_id'] != user_id:
            return jsonify({'success': False, 'message': 'Not authorized'}), 403
        
        if exchange['status'] != 'PENDING':
            return jsonify({'success': False, 'message': 'Exchange is no longer pending'}), 400
        
        # Update exchange status
        db.execute('UPDATE exchange SET status = ? WHERE exchg_id = ?', 
                   ('ACCEPTED', exchange_id))
        
        # Update book owners
        db.execute('UPDATE book SET owner_id = ? WHERE book_id = ?', 
                   (exchange['receiver_id'], exchange['book1_id']))
        db.execute('UPDATE book SET owner_id = ? WHERE book_id = ?', 
                   (exchange['initiator_id'], exchange['book2_id']))
        
        log_action('EXCHANGE_ACCEPTED', f'User {session["name"]} accepted exchange')
        
        db.commit()
        db.close()
        return jsonify({'success': True, 'message': 'Exchange completed successfully'})
    except Exception as e:
        db.close()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/exchange/<int:exchange_id>/reject', methods=['POST'])
@login_required
def reject_exchange(exchange_id):
    """Reject exchange request"""
    db = get_db()
    user_id = session['user_id']
    
    try:
        exchange = db.execute('SELECT * FROM exchange WHERE exchg_id = ?', 
                             (exchange_id,)).fetchone()
        
        if not exchange:
            return jsonify({'success': False, 'message': 'Exchange not found'}), 404
        
        if exchange['receiver_id'] != user_id:
            return jsonify({'success': False, 'message': 'Not authorized'}), 403
        
        # Update exchange status
        db.execute('UPDATE exchange SET status = ? WHERE exchg_id = ?', 
                   ('REJECTED', exchange_id))
        
        log_action('EXCHANGE_REJECTED', f'User {session["name"]} rejected exchange')
        
        db.commit()
        db.close()
        return jsonify({'success': True, 'message': 'Exchange rejected'})
    except Exception as e:
        db.close()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/exchanges')
@admin_required
def admin_exchanges():
    """Admin view of all exchanges"""
    db = get_db()
    
    exchanges = db.execute('''
        SELECT e.*, 
               u1.name as initiator_name, u1.email as initiator_email,
               u2.name as receiver_name, u2.email as receiver_email,
               b1.title as book1_title,
               b2.title as book2_title
        FROM exchange e
        JOIN "user" u1 ON e.initiator_id = u1.user_id
        JOIN "user" u2 ON e.receiver_id = u2.user_id
        JOIN book b1 ON e.book1_id = b1.book_id
        JOIN book b2 ON e.book2_id = b2.book_id
        ORDER BY e.created_at DESC
    ''').fetchall()
    
    db.close()
    return render_template('admin_exchanges.html', exchanges=exchanges)

@app.route('/admin/audit-log')
@admin_required
def admin_audit_log():
    return render_template('admin_audit_log.html', audit_log=AUDIT_LOG[::-1])

@app.route('/api/admin/audit-log')
@admin_required
def api_audit_log():
    """Real-time audit log endpoint"""
    return jsonify({'audit_log': AUDIT_LOG[::-1]})

# ==================== ANALYTICS & REPORTS ROUTES ====================

@app.route('/analytics')
def analytics():
    """Main analytics dashboard"""
    if 'user_id' not in session and 'admin_id' not in session:
        return redirect(url_for('login'))
    
    db = get_db()
    
    try:
        # Query 1: Top sellers
        top_sellers = db.execute('''
            SELECT u.user_id,
                   u.name,
                   u.email,
                   COUNT(DISTINCT b.book_id) AS books_listed,
                   COUNT(DISTINCT t.trans_id) AS total_transactions,
                   COALESCE(SUM(t.amount), 0) AS total_sales_value,
                   ROUND(COALESCE(AVG(t.amount), 0), 2) AS avg_transaction_value,
                   COUNT(DISTINCT bd.bid_id) AS total_bids_received
            FROM "user" u
            LEFT JOIN book b ON u.user_id = b.owner_id
            LEFT JOIN transactions t ON u.user_id = t.seller_id
            LEFT JOIN auction a ON b.book_id = a.book_id
            LEFT JOIN bid bd ON a.auction_id = bd.auction_id
            GROUP BY u.user_id, u.name, u.email
            HAVING COUNT(DISTINCT t.trans_id) > 0
            ORDER BY total_sales_value DESC
            LIMIT 10
        ''').fetchall()
        
        # Query 2: Active auctions with engagement
        active_auctions = db.execute('''
            SELECT a.auction_id,
                   b.title,
                   b.author,
                   u.name AS seller_name,
                   a.starting_bid,
                   COUNT(DISTINCT bd.bid_id) AS bid_count,
                   ROUND(AVG(bd.bid_amount), 2) AS avg_bid_amount,
                   MAX(bd.bid_amount) AS highest_bid,
                   CASE 
                       WHEN COUNT(DISTINCT bd.bid_id) > 2 THEN 'High Engagement'
                       WHEN COUNT(DISTINCT bd.bid_id) > 0 THEN 'Moderate'
                       ELSE 'No Bids'
                   END AS engagement_level,
                   CAST((julianday(a.end_date) - julianday('now')) AS INTEGER) AS days_remaining
            FROM auction a
            JOIN book b ON a.book_id = b.book_id
            JOIN "user" u ON b.owner_id = u.user_id
            LEFT JOIN bid bd ON a.auction_id = bd.auction_id
            WHERE a.is_finalized = 'N' 
            AND datetime(a.end_date) > datetime('now')
            GROUP BY a.auction_id, b.title, b.author, u.name, a.starting_bid, a.end_date
            ORDER BY bid_count DESC
            LIMIT 15
        ''').fetchall()
        
        # Query 3: Active buyers with win rates
        active_buyers = db.execute('''
            SELECT u.user_id,
                   u.name,
                   u.email,
                   COALESCE(active_stats.total_bids_placed, 0) AS total_bids_placed,
                   COALESCE(active_stats.auctions_participated, 0) AS auctions_participated,
                   COALESCE(active_stats.avg_bid_amount, 0) AS avg_bid_amount,
                   COALESCE(active_stats.winning_bids, 0) AS winning_bids,
                   ROUND(
                       CASE 
                           WHEN COALESCE(active_stats.total_bids_placed, 0) = 0 THEN 0
                           ELSE (COALESCE(active_stats.winning_bids, 0) * 100.0 / COALESCE(active_stats.total_bids_placed, 0))
                       END, 2
                   ) AS win_rate_percent
            FROM "user" u
            LEFT JOIN (
                SELECT bd.buyer_id,
                       COUNT(DISTINCT bd.bid_id) AS total_bids_placed,
                       COUNT(DISTINCT bd.auction_id) AS auctions_participated,
                       ROUND(AVG(bd.bid_amount), 2) AS avg_bid_amount,
                       COUNT(DISTINCT t.trans_id) AS winning_bids
                FROM bid bd
                LEFT JOIN transactions t ON bd.buyer_id = t.buyer_id
                GROUP BY bd.buyer_id
            ) active_stats ON u.user_id = active_stats.buyer_id
            WHERE COALESCE(active_stats.total_bids_placed, 0) > 0
            ORDER BY COALESCE(active_stats.total_bids_placed, 0) DESC
            LIMIT 10
        ''').fetchall()
        
        # Query 4: Genre statistics
        genre_stats = db.execute('''
            SELECT b.genre,
                   COUNT(DISTINCT b.book_id) AS books_in_genre,
                   COUNT(DISTINCT a.auction_id) AS auctions_held,
                   COUNT(DISTINCT bd.bid_id) AS total_bids,
                   ROUND(AVG(bd.bid_amount), 2) AS avg_bid_amount,
                   ROUND(AVG(t.amount), 2) AS avg_sale_price,
                   COUNT(DISTINCT t.trans_id) AS successful_sales
            FROM book b
            LEFT JOIN auction a ON b.book_id = a.book_id
            LEFT JOIN bid bd ON a.auction_id = bd.auction_id
            LEFT JOIN transactions t ON b.book_id = t.book_id
            WHERE b.genre IS NOT NULL
            GROUP BY b.genre
            HAVING COUNT(DISTINCT b.book_id) > 0
            ORDER BY total_bids DESC
        ''').fetchall()
        
        # Query 5: Overall marketplace statistics
        stats = db.execute('''
            SELECT 
                COUNT(DISTINCT u.user_id) AS total_users,
                COUNT(DISTINCT b.book_id) AS total_books,
                COUNT(DISTINCT a.auction_id) AS total_auctions,
                COUNT(DISTINCT bd.bid_id) AS total_bids,
                COUNT(DISTINCT t.trans_id) AS total_transactions,
                ROUND(COALESCE(SUM(t.amount), 0), 2) AS total_revenue,
                ROUND(COALESCE(AVG(t.amount), 0), 2) AS avg_transaction_value
            FROM "user" u
            LEFT JOIN book b ON u.user_id = b.owner_id
            LEFT JOIN auction a ON b.book_id = a.book_id
            LEFT JOIN bid bd ON a.auction_id = bd.auction_id
            LEFT JOIN transactions t ON b.book_id = t.book_id
        ''').fetchone()
        
        db.close()
        
        return render_template('analytics.html',
                             top_sellers=top_sellers,
                             active_auctions=active_auctions,
                             active_buyers=active_buyers,
                             genre_stats=genre_stats,
                             stats=stats)
    
    except Exception as e:
        db.close()
        return render_template('error.html', error=f"Analytics query failed: {str(e)}"), 500

@app.route('/analytics/seller-performance')
@admin_required
def seller_performance():
    """Detailed seller performance scorecard"""
    db = get_db()
    
    try:
        sellers = db.execute('''
            SELECT seller_id,
                   seller_name,
                   book_id,
                   book_title,
                   sold_price,
                   total_books_sold,
                   avg_sale_price,
                   highest_sale_price,
                   ROUND(((sold_price - avg_sale_price) / CAST(NULLIF(avg_sale_price, 0) AS FLOAT) * 100), 2) AS price_variance_percent
            FROM (
                SELECT t.seller_id,
                       u.name AS seller_name,
                       t.book_id,
                       b.title AS book_title,
                       t.amount AS sold_price,
                       ROW_NUMBER() OVER (PARTITION BY t.seller_id ORDER BY t.amount DESC) AS rn,
                       COUNT(*) OVER (PARTITION BY t.seller_id) AS total_books_sold,
                       ROUND(AVG(t.amount) OVER (PARTITION BY t.seller_id), 2) AS avg_sale_price,
                       MAX(t.amount) OVER (PARTITION BY t.seller_id) AS highest_sale_price
                FROM transactions t
                JOIN "user" u ON t.seller_id = u.user_id
                JOIN book b ON t.book_id = b.book_id
            )
            WHERE rn = 1
            ORDER BY sold_price DESC
        ''').fetchall()
        
        db.close()
        return render_template('seller_performance.html', sellers=sellers)
    
    except Exception as e:
        db.close()
        return render_template('error.html', error=f"Seller performance query failed: {str(e)}"), 500

@app.route('/analytics/unsold-books')
@admin_required
def unsold_books():
    """Books with bidding activity but not sold"""
    db = get_db()
    
    try:
        books = db.execute('''
            SELECT b.book_id,
                   b.title,
                   b.author,
                   u.name AS owner_name,
                   (SELECT COUNT(DISTINCT bd.bid_id) 
                    FROM auction a2
                    JOIN bid bd ON a2.auction_id = bd.auction_id
                    WHERE a2.book_id = b.book_id) AS total_bids_received,
                   (SELECT MAX(bd.bid_amount)
                    FROM auction a2
                    JOIN bid bd ON a2.auction_id = bd.auction_id
                    WHERE a2.book_id = b.book_id) AS highest_bid_amount,
                   (SELECT MIN(bd.bid_amount)
                    FROM auction a2
                    JOIN bid bd ON a2.auction_id = bd.auction_id
                    WHERE a2.book_id = b.book_id) AS lowest_bid_amount
            FROM book b
            JOIN "user" u ON b.owner_id = u.user_id
            WHERE EXISTS (
                SELECT 1
                FROM auction a
                JOIN bid bd ON bd.auction_id = a.auction_id
                WHERE a.book_id = b.book_id
            )
            AND NOT EXISTS (
                SELECT 1 FROM transactions t WHERE t.book_id = b.book_id
            )
            ORDER BY total_bids_received DESC
        ''').fetchall()
        
        db.close()
        return render_template('unsold_books.html', books=books)
    
    except Exception as e:
        db.close()
        return render_template('error.html', error=f"Unsold books query failed: {str(e)}"), 500

@app.route('/analytics/user-engagement')
@admin_required
def user_engagement():
    """User engagement scorecard"""
    db = get_db()
    
    try:
        users = db.execute('''
            SELECT u.user_id,
                   u.name,
                   u.email,
                   u.role,
                   COALESCE(seller_stats.books_listed, 0) AS books_listed,
                   COALESCE(seller_stats.total_sales, 0) AS total_sales_amount,
                   COALESCE(buyer_stats.bids_placed, 0) AS bids_placed,
                   COALESCE(buyer_stats.auctions_won, 0) AS auctions_won,
                   COALESCE(exchg_init.exchanges_initiated, 0) AS exchanges_initiated,
                   COALESCE(exchg_stats.exchanges_received, 0) AS exchanges_received,
                   ROUND(
                       COALESCE(seller_stats.books_listed, 0) * 5 +
                       COALESCE(seller_stats.total_sales, 0) / 100 +
                       COALESCE(buyer_stats.bids_placed, 0) * 2 +
                       COALESCE(buyer_stats.auctions_won, 0) * 10 +
                       COALESCE(exchg_init.exchanges_initiated, 0) * 3 +
                       COALESCE(exchg_stats.exchanges_received, 0) * 3
                   , 2) AS engagement_score
            FROM "user" u
            LEFT JOIN (
                SELECT b.owner_id, COUNT(DISTINCT b.book_id) AS books_listed, 
                        COALESCE(SUM(t.amount), 0) AS total_sales
                FROM book b
                LEFT JOIN transactions t ON b.book_id = t.book_id
                GROUP BY b.owner_id
            ) seller_stats ON u.user_id = seller_stats.owner_id
            LEFT JOIN (
                SELECT bd.buyer_id, COUNT(DISTINCT bd.bid_id) AS bids_placed,
                        COUNT(DISTINCT t.trans_id) AS auctions_won
                FROM bid bd
                LEFT JOIN transactions t ON bd.buyer_id = t.buyer_id
                GROUP BY bd.buyer_id
            ) buyer_stats ON u.user_id = buyer_stats.buyer_id
            LEFT JOIN (
                SELECT initiator_id, COUNT(DISTINCT exchg_id) AS exchanges_initiated
                FROM exchange
                GROUP BY initiator_id
            ) exchg_init ON u.user_id = exchg_init.initiator_id
            LEFT JOIN (
                SELECT receiver_id, COUNT(DISTINCT exchg_id) AS exchanges_received
                FROM exchange
                GROUP BY receiver_id
            ) exchg_stats ON u.user_id = exchg_stats.receiver_id
            ORDER BY engagement_score DESC
        ''').fetchall()
        
        db.close()
        return render_template('user_engagement.html', users=users)
    
    except Exception as e:
        db.close()
        return render_template('error.html', error=f"User engagement query failed: {str(e)}"), 500

@app.route('/api/analytics/data/<report_type>')
def api_analytics_data(report_type):
    """API endpoint for analytics data"""
    if 'user_id' not in session and 'admin_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    db = get_db()
    
    try:
        if report_type == 'top-sellers':
            data = db.execute('''
                SELECT u.name, COUNT(DISTINCT t.trans_id) as transactions, SUM(t.amount) as revenue
                FROM "user" u
                LEFT JOIN transactions t ON u.user_id = t.seller_id
                GROUP BY u.user_id, u.name
                HAVING COUNT(DISTINCT t.trans_id) > 0
                ORDER BY revenue DESC
                LIMIT 5
            ''').fetchall()
        
        elif report_type == 'auction-engagement':
            data = db.execute('''
                SELECT b.title, COUNT(bd.bid_id) as bid_count, MAX(bd.bid_amount) as highest_bid
                FROM auction a
                JOIN book b ON a.book_id = b.book_id
                LEFT JOIN bid bd ON a.auction_id = bd.auction_id
                WHERE a.is_finalized = 'N'
                GROUP BY a.auction_id, b.title
                ORDER BY bid_count DESC
                LIMIT 10
            ''').fetchall()
        
        elif report_type == 'genre-distribution':
            data = db.execute('''
                SELECT genre, COUNT(*) as count
                FROM book
                WHERE genre IS NOT NULL
                GROUP BY genre
                ORDER BY count DESC
            ''').fetchall()
        
        else:
            return jsonify({'error': 'Invalid report type'}), 400
        
        db.close()
        return jsonify({'data': [dict(row) for row in data]})
    
    except Exception as e:
        db.close()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        init_db()
    app.run(debug=True)

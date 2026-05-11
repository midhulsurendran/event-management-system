import sqlite3
import os
from flask import Flask, render_template, request, redirect, session, url_for, flash

app = Flask(__name__)
app.secret_key = "final_year_project_secret_key"  # Change this for production
DB_NAME = "database.db"

# --- Database Connection Helper ---
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Allows accessing columns by name (row['email'])
    return conn

# --- Initialize Database (Run once) ---
def init_db():
    conn = get_db_connection()
    
    # 1. Create Tables (Schema)
    with open('schema.sql') as f:
        conn.executescript(f.read())
    
    # 2. Create Default Admin Account
    # Username: admin | Password: admin123 | Security Ans: admin
    try:
        conn.execute("INSERT INTO users (name, email, password, security_answer, role) VALUES (?, ?, ?, ?, ?)",
                     ('System Admin', 'admin', 'admin123', 'admin', 'admin'))
        print("Admin account created.")
    except sqlite3.IntegrityError:
        pass # Admin already exists

    # 3. Seed Packages (If table is empty)
    cur = conn.cursor()
    cur.execute("SELECT count(*) FROM packages")
    if cur.fetchone()[0] == 0:
        packages = [
            ('Wedding', 200000, 'The Royal Wedding Package', 
             'Welcome Drinks: Mocktails | Food: 15 Varieties (Veg/NonVeg) | Decor: Floral Mandap & Stage | Music: DJ & Live Band | Vehicle: Vintage Car | Photography: Drone & Candid',
             'https://images.unsplash.com/photo-1519741497674-611481863552?w=500'),
            
            ('Birthday Party', 15000, 'Fun & Joy Kids Package', 
             'Food: Burger, Fries, Cake, Soft Drinks | Decor: Balloon Arch & Theme Cutouts | Entertainment: Magician & Games | Music: Kids Playlist',
             'https://images.unsplash.com/photo-1530103862676-de3c9ca5958b?w=500'),
            
            ('Engagement', 50000, 'Elegant Ring Ceremony', 
             'Food: 3 Course Meal (Starter, Main, Dessert) | Decor: Ring Tray & Backdrop | Music: Soft Instrumental | Photography: Couple Portrait Session',
             'https://images.unsplash.com/photo-1522673607200-1645062cd495?w=500'),
            
            ('Corporate Event', 80000, 'Professional Business Meet', 
             'Food: Hi-Tea & Buffet Lunch | Decor: Branding & Podium | Tech: Projector & Sound System | Seating: Round Table Conference',
             'https://images.unsplash.com/photo-1511578314322-379afb476865?w=500'),
            
            ('Family Get-Together', 20000, 'Cozy Family Dinner', 
             'Food: Home-style Buffet | Decor: Fairy Lights & Seating | Entertainment: Karaoke System | Games: Tambola & Antakshari',
             'https://images.unsplash.com/photo-1511795409834-ef04bbd61622?w=500')
        ]
        cur.executemany("INSERT INTO packages (name, price, description, features, image_url) VALUES (?, ?, ?, ?, ?)", packages)
        conn.commit()
        print("Packages Seeded Successfully!")
    
    conn.close()

# --- ROUTES ---

@app.route('/')
def home():
    # Always show Landing Page first (Manual Login required)
    return render_template('index.html')

# 1. Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        security_answer = request.form['security_answer'] # For forgot password
        
        conn = get_db_connection()
        try:
            conn.execute("INSERT INTO users (name, email, password, security_answer) VALUES (?, ?, ?, ?)",
                         (name, email, password, security_answer))
            conn.commit()
            flash("Registration Successful! Please Login.")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Email or Username already exists!")
        finally:
            conn.close()
    return render_template('register.html')

# 2. Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    # If GET request, show the login form
    if request.method == 'GET':
        if 'user_id' in session:
            return redirect(url_for('user_dashboard'))
        return render_template('login.html')

    # If POST request, process the login
    email = request.form['email']
    password = request.form['password']
    
    conn = get_db_connection()
    # Check for Email OR Username (allows 'admin' login)
    user = conn.execute("SELECT * FROM users WHERE (email = ? OR email = ?) AND password = ?", 
                        (email, email, password)).fetchone()
    conn.close()

    if user:
        session['user_id'] = user['id']
        session['role'] = user['role']
        session['name'] = user['name']
        
        if user['role'] == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))
    else:
        flash("Invalid Credentials. Please try again.")
        return render_template('login.html')

# 3. Forgot Password
@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']
        security_answer = request.form['security_answer']
        new_password = request.form['new_password']
        
        conn = get_db_connection()
        user = conn.execute("SELECT * FROM users WHERE email = ? AND security_answer = ?", (email, security_answer)).fetchone()
        
        if user:
            conn.execute("UPDATE users SET password = ? WHERE id = ?", (new_password, user['id']))
            conn.commit()
            conn.close()
            flash("Password Reset Successful! Please Login.")
            return redirect(url_for('login'))
        else:
            conn.close()
            flash("Incorrect Email or Security Answer.")
            
    return render_template('forgot_password.html')

# 4. User Dashboard
@app.route('/dashboard')
def user_dashboard():
    if 'user_id' not in session: return redirect(url_for('home'))
    
    conn = get_db_connection()
    bookings = conn.execute("SELECT * FROM bookings WHERE user_id = ?", (session['user_id'],)).fetchall()
    conn.close()
    return render_template('user_dashboard.html', bookings=bookings, name=session['name'])

# 5. Packages List (Menu Card)
@app.route('/packages')
def package_list():
    conn = get_db_connection()
    packages = conn.execute("SELECT * FROM packages").fetchall()
    conn.close()
    return render_template('packages.html', packages=packages)

# 6. Package Details
@app.route('/package/<int:id>')
def package_details(id):
    conn = get_db_connection()
    pkg = conn.execute("SELECT * FROM packages WHERE id = ?", (id,)).fetchone()
    conn.close()
    return render_template('package_details.html', pkg=pkg)

# 7. Book Event
# --- Update this specific route in app.py ---

# --- Replace this route in app.py ---

# --- Update this specific route in app.py ---

@app.route('/book', methods=['GET', 'POST'])
def book_event():
    if 'user_id' not in session: return redirect(url_for('home'))
    
    conn = get_db_connection() # Open early to use for both GET and POST

    if request.method == 'POST':
        event_type = request.form['event_type']
        package = request.form['package']
        services = request.form.getlist('services')
        venue = request.form['venue']
        guests = int(request.form['guests'])
        date = request.form['date']
        emi_months = int(request.form['emi_months'])
        specifications = request.form['specifications'] 

        # 1. Fetch the REAL base price from the packages table based on the selected event
        pkg_data = conn.execute("SELECT price FROM packages WHERE name = ?", (event_type,)).fetchone()
        base_price = pkg_data['price'] if pkg_data else 5000 # Fallback to 5000 if not found

        # 2. Calculate rest of the price
        food_price = 300 if package == 'Veg' else 500
        service_cost = 0
        if 'Decoration' in services: service_cost += 10000
        if 'Music' in services: service_cost += 5000
        if 'Photography' in services: service_cost += 8000
        
        total_price = base_price + (food_price * guests) + service_cost
        services_str = ", ".join(services)

        # 3. Save to Database
        conn.execute("""INSERT INTO bookings 
            (user_id, event_type, package_type, services, venue, guest_count, date, total_price, emi_months, specifications)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (session['user_id'], event_type, package, services_str, venue, guests, date, total_price, emi_months, specifications))
        conn.commit()
        conn.close()
        
        emi_val = round(total_price/emi_months, 2)
        return render_template('thanks.html', price=total_price, emi=emi_val)

    # GET Request: Fetch packages with their PRICES
    packages_list = conn.execute("SELECT id, name, price FROM packages").fetchall()
    conn.close()
    
    return render_template('book_event.html', packages_list=packages_list)

# 8. Edit Event
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_event(id):
    if 'user_id' not in session: return redirect(url_for('home'))
    
    conn = get_db_connection()
    booking = conn.execute("SELECT * FROM bookings WHERE id = ?", (id,)).fetchone()
    
    if request.method == 'POST':
        guests = int(request.form['guests'])
        package = request.form['package']
        services = request.form.getlist('services')
        
        # Recalculate Price
        base_price = 5000
        food_price = 300 if package == 'Veg' else 500
        service_cost = 0
        if 'Decoration' in services: service_cost += 10000
        if 'Music' in services: service_cost += 5000
        if 'Photography' in services: service_cost += 8000
        
        total_price = base_price + (food_price * guests) + service_cost
        services_str = ", ".join(services)

        conn.execute("""UPDATE bookings SET 
            guest_count = ?, package_type = ?, services = ?, total_price = ?
            WHERE id = ?""", (guests, package, services_str, total_price, id))
        conn.commit()
        conn.close()
        flash("Booking Updated Successfully!")
        return redirect(url_for('user_dashboard'))

    conn.close()
    return render_template('edit_event.html', booking=booking)

# 9. Cancel Event
@app.route('/cancel/<int:id>', methods=['GET', 'POST'])
def cancel_event(id):
    if 'user_id' not in session: return redirect(url_for('home'))

    if request.method == 'POST':
        reason = request.form['reason']
        conn = get_db_connection()
        conn.execute("UPDATE bookings SET status = 'Cancelled', cancellation_reason = ? WHERE id = ?", (reason, id))
        conn.commit()
        conn.close()
        flash("Booking Cancelled.")
        return redirect(url_for('user_dashboard'))

    return render_template('cancel_event.html', id=id)

# 10. Submit Feedback
@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    if 'user_id' not in session: return redirect(url_for('home'))
    
    message = request.form['message']
    user_id = session['user_id']
    
    conn = get_db_connection()
    conn.execute("INSERT INTO feedback (user_id, message) VALUES (?, ?)", (user_id, message))
    conn.commit()
    conn.close()
    
    flash("Thank you for your feedback!")
    return redirect(url_for('user_dashboard'))

# 11. Admin Dashboard
# --- Update this route in app.py ---

@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    
    # 1. Fetch All Bookings
    bookings = conn.execute("SELECT b.*, u.name FROM bookings b JOIN users u ON b.user_id = u.id").fetchall()
    
    # 2. Fetch All Feedback
    feedbacks = conn.execute("SELECT f.*, u.name FROM feedback f JOIN users u ON f.user_id = u.id ORDER BY f.id DESC").fetchall()

    # 3. CALCULATE TOTAL EARNINGS (Only for 'Confirmed' bookings)
    # If you want to show potential earnings from *all* bookings, remove "WHERE status = 'Confirmed'"
    earnings_data = conn.execute("SELECT SUM(total_price) FROM bookings WHERE status = 'Confirmed'").fetchone()[0]
    
    # If no bookings exist, the result is None, so we set it to 0
    total_earnings = earnings_data if earnings_data else 0

    # 4. Count Total Bookings
    total_bookings = len(bookings)

    conn.close()
    
    return render_template('admin_dashboard.html', 
                           bookings=bookings, 
                           feedbacks=feedbacks, 
                           total_earnings=total_earnings,
                           total_bookings=total_bookings)

# --- Add these Routes to app.py (Admin Package Management) ---

# 1. List All Packages (Admin View)
@app.route('/admin/packages')
def admin_packages():
    if session.get('role') != 'admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    packages = conn.execute("SELECT * FROM packages").fetchall()
    conn.close()
    return render_template('admin_packages.html', packages=packages)

# 2. Add New Package
@app.route('/admin/package/add', methods=['GET', 'POST'])
def add_package():
    if session.get('role') != 'admin': return redirect(url_for('home'))
    
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        description = request.form['description']
        features = request.form['features'] # "Item 1 | Item 2 | Item 3"
        image_url = request.form['image_url']
        
        conn = get_db_connection()
        conn.execute("INSERT INTO packages (name, price, description, features, image_url) VALUES (?, ?, ?, ?, ?)",
                     (name, price, description, features, image_url))
        conn.commit()
        conn.close()
        flash("Package Added Successfully!")
        return redirect(url_for('admin_packages'))
        
    return render_template('package_form.html', action='Add')

# 3. Edit Existing Package
@app.route('/admin/package/edit/<int:id>', methods=['GET', 'POST'])
def edit_package(id):
    if session.get('role') != 'admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        description = request.form['description']
        features = request.form['features']
        image_url = request.form['image_url']
        
        conn.execute("UPDATE packages SET name=?, price=?, description=?, features=?, image_url=? WHERE id=?",
                     (name, price, description, features, image_url, id))
        conn.commit()
        conn.close()
        flash("Package Updated Successfully!")
        return redirect(url_for('admin_packages'))
    
    # GET request: Load existing data
    pkg = conn.execute("SELECT * FROM packages WHERE id = ?", (id,)).fetchone()
    conn.close()
    return render_template('package_form.html', action='Edit', pkg=pkg)

# 4. Delete Package
@app.route('/admin/package/delete/<int:id>')
def delete_package(id):
    if session.get('role') != 'admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    conn.execute("DELETE FROM packages WHERE id = ?", (id,)).commit()
    conn.close()
    flash("Package Deleted!")
    return redirect(url_for('admin_packages'))

# 12. Admin Actions (Approve/Reject)
@app.route('/admin/action/<int:id>/<action>')
def admin_action(id, action):
    if session.get('role') != 'admin': return redirect(url_for('home'))
    
    conn = get_db_connection()
    if action == 'approve':
        conn.execute("UPDATE bookings SET status = 'Confirmed' WHERE id = ?", (id,))
        flash(f"Booking #{id} Approved!")
    elif action == 'reject':
        conn.execute("UPDATE bookings SET status = 'Rejected' WHERE id = ?", (id,))
        flash(f"Booking #{id} Rejected!")
        
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

# 13. Logout
@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for('home'))

if __name__ == '__main__':
    # Initialize DB (creates file if not exists)
    init_db()
    # Run App
    app.run(debug=True)
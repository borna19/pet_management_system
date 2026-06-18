from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
import os
from functools import wraps
import random
import string
from datetime import datetime

# Razorpay Init
try:
    import razorpay
    RAZORPAY_KEY_ID = 'rzp_test_Sc4e1Z3eRnuCyV'
    RAZORPAY_KEY_SECRET = 'JmlRpVG1J8LH4EgBs2HWcDwr'
    client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))
except: client = None

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Database Connection
def get_db_connection():
    return mysql.connector.connect(host='localhost', user='root', password='', database='pet_adoption')

# Decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('home', auth_trigger='login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('home', auth_trigger='login'))
        return f(*args, **kwargs)
    return decorated_function

# ROUTES
@app.route('/')
def home():
    selected_category = request.args.get('category', '')
    auth_trigger = request.args.get('auth_trigger', '')
    pets = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM pets WHERE status = 'Available'"
        params = []
        if selected_category:
            query += " AND category = %s"; params.append(selected_category)
        query += " ORDER BY id DESC LIMIT 6"
        cursor.execute(query, params)
        pets = cursor.fetchall()
        cursor.close(); conn.close()
    except: pass
    return render_template('index.html', pets=pets, selected_category=selected_category, shelters=[], auth_trigger=auth_trigger)

@app.route('/about')
def about():
    testimonials = [{'name': 'Sarah & Cooper', 'story': 'Adopting Cooper was the best decision we ever made.', 'avatar': 'https://i.pravatar.cc/150?u=sarah', 'pet_name': 'Cooper'}]
    return render_template('about.html', testimonials=testimonials)

@app.route('/login', methods=['POST'])
def login():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email = %s", (request.form['email'],))
        user = cursor.fetchone()
        if user and check_password_hash(user['password'], request.form['password']):
            session['user_id'] = user['id']; session['username'] = user['username']; session['role'] = user['role']
            return redirect(url_for('admin_dashboard' if user['role'] == 'admin' else 'user_dashboard'))
        flash('Invalid credentials.', 'danger')
        return redirect(url_for('home', auth_trigger='login'))
    except: return redirect(url_for('home'))

@app.route('/signup', methods=['POST'])
def signup():
    try:
        hashed_pw = generate_password_hash(request.form['password'])
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("INSERT INTO users (full_name, username, email, password) VALUES (%s, %s, %s, %s)", (request.form['full_name'], request.form['username'], request.form['email'], hashed_pw))
        conn.commit(); cursor.close(); conn.close()
        return redirect(url_for('home', auth_trigger='login'))
    except: return redirect(url_for('home', auth_trigger='signup'))

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('home'))

# --- ADMIN ROUTES ---
@app.route('/admin')
@admin_required
def admin_dashboard():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) FROM pets"); total_pets = cursor.fetchone()['COUNT(*)']
        cursor.execute("SELECT COUNT(*) FROM pets WHERE status = 'Adopted'"); total_adoptions = cursor.fetchone()['COUNT(*)']
        cursor.execute("SELECT COUNT(*) FROM users"); total_users = cursor.fetchone()['COUNT(*)']
        cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'Pending'"); pending_apps = cursor.fetchone()['COUNT(*)']
        cursor.execute("SELECT COUNT(*) FROM pets WHERE status = 'Available'"); available_pets = cursor.fetchone()['COUNT(*)']
        cursor.execute("SELECT * FROM pets ORDER BY id DESC LIMIT 5"); recent_pets = cursor.fetchall()
        cursor.close(); conn.close()
        return render_template('admin_dashboard.html', total_pets=total_pets, total_adoptions=total_adoptions, total_users=total_users, total_donations=total_adoptions*150, pending_apps=pending_apps, available_pets=available_pets, recent_pets=recent_pets)
    except: return redirect(url_for('home'))

@app.route('/admin/payments')
@admin_required
def manage_payments():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'Pending'"); pending_apps = cursor.fetchone()['COUNT(*)']
        cursor.execute("SELECT a.*, p.name as item_cause, u.username as user_donor FROM applications a JOIN pets p ON a.pet_id = p.id JOIN users u ON a.user_id = u.id")
        apps = cursor.fetchall()
        transactions = []
        total_rev = 0
        for a in apps:
            transactions.append({'type': 'Adoption', 'amount': 150, 'item_cause': a['item_cause'], 'user_donor': a['user_donor'], 'date': a['applied_at'], 'status': a['payment_status']})
            if a['payment_status'] == 'Paid': total_rev += 150
        cursor.close(); conn.close()
        return render_template('admin_payments.html', transactions=transactions, total_revenue=total_rev, total_adoptions_revenue=total_rev, total_donations_amount=0, pending_payments_amount=0, pending_apps=pending_apps)
    except: return redirect(url_for('admin_dashboard'))

@app.route('/admin/users')
@admin_required
def manage_users():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users ORDER BY id DESC"); all_users = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'Pending'"); pending_apps = cursor.fetchone()['COUNT(*)']
        cursor.close(); conn.close()
        return render_template('admin_users.html', all_users=all_users, pending_apps=pending_apps)
    except: return redirect(url_for('admin_dashboard'))

@app.route('/admin/inventory')
@admin_required
def pet_inventory():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pets ORDER BY id DESC"); all_pets = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'Pending'"); pending_apps = cursor.fetchone()['COUNT(*)']
        cursor.close(); conn.close()
        return render_template('admin_inventory.html', all_pets=all_pets, pending_apps=pending_apps)
    except: return redirect(url_for('admin_dashboard'))

@app.route('/admin/applications')
@admin_required
def view_applications():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT a.*, p.name as pet_name, p.image_url as pet_image, u.username as user_name FROM applications a JOIN pets p ON a.pet_id = p.id JOIN users u ON a.user_id = u.id ORDER BY a.applied_at DESC")
        apps = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'Pending'"); pending_apps = cursor.fetchone()['COUNT(*)']
        cursor.close(); conn.close()
        return render_template('admin_applications.html', applications=apps, pending_apps=pending_apps)
    except: return redirect(url_for('admin_dashboard'))

@app.route('/admin/approve/<int:app_id>')
@admin_required
def approve_application(app_id):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("UPDATE applications SET status = 'Approved' WHERE id = %s", (app_id,))
        conn.commit(); cursor.close(); conn.close()
        return redirect(url_for('view_applications'))
    except: return redirect(url_for('view_applications'))

@app.route('/admin/add-pet', methods=['GET', 'POST'])
@admin_required
def add_pet():
    if request.method == 'POST':
        try:
            conn = get_db_connection(); cursor = conn.cursor()
            query = "INSERT INTO pets (name, category, age, breed, gender, location, image_url, description, status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(query, (request.form['name'], request.form['category'], request.form['age'], request.form['breed'], request.form['gender'], request.form['location'], request.form['image_url'], request.form['description'], 'Available'))
            conn.commit(); cursor.close(); conn.close()
            return redirect(url_for('admin_dashboard'))
        except: flash('Error adding pet', 'danger')
    return render_template('add_pet.html')

@app.route('/admin/categories')
@admin_required
def manage_categories():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT category, COUNT(*) as count FROM pets GROUP BY category")
        cats = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) FROM applications WHERE status = 'Pending'"); pending_apps = cursor.fetchone()['COUNT(*)']
        cursor.close(); conn.close()
        return render_template('admin_categories.html', categories=cats, pending_apps=pending_apps)
    except: return redirect(url_for('admin_dashboard'))

@app.route('/admin/category/delete/<string:cat_name>')
@admin_required
def delete_category(cat_name):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("DELETE FROM pets WHERE category = %s", (cat_name,))
        conn.commit(); cursor.close(); conn.close()
        flash(f"Category {cat_name} and its pets deleted.", "success")
        return redirect(url_for('manage_categories'))
    except: return redirect(url_for('manage_categories'))

# --- USER ROUTES ---
@app.route('/dashboard')
@login_required
def user_dashboard():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT a.*, p.name as pet_name, p.breed as pet_breed, p.image_url as pet_image FROM applications a JOIN pets p ON a.pet_id = p.id WHERE a.user_id = %s ORDER BY a.applied_at DESC", (session['user_id'],))
        apps = cursor.fetchall()
        cursor.execute("SELECT COUNT(*) FROM applications WHERE user_id = %s AND status = 'Approved' AND payment_status = 'Paid'", (session['user_id'],))
        approved_count = cursor.fetchone()['COUNT(*)']
        cursor.close(); conn.close()
        return render_template('user_dashboard.html', applications=apps, approved_count=approved_count, current_year=datetime.now().year)
    except: return redirect(url_for('home'))

@app.route('/checkout/<int:app_id>')
@login_required
def checkout(app_id):
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT a.*, p.name as pet_name, p.breed as pet_breed, p.image_url as pet_image FROM applications a JOIN pets p ON a.pet_id = p.id WHERE a.id = %s AND a.user_id = %s AND a.status = 'Approved'", (app_id, session['user_id']))
        application = cursor.fetchone()
        if not application: return redirect(url_for('user_dashboard'))
        order_id = None
        if client:
            payment = client.order.create(data={ "amount": 15000, "currency": "INR", "receipt": f"receipt_{app_id}" })
            order_id = payment['id']
        cursor.close(); conn.close()
        return render_template('checkout.html', app=application, razorpay_order_id=order_id, razorpay_key_id=RAZORPAY_KEY_ID if client else "")
    except: return redirect(url_for('user_dashboard'))

@app.route('/process-payment/<int:app_id>', methods=['POST'])
@login_required
def process_payment(app_id):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("UPDATE applications SET payment_status = 'Paid' WHERE id = %s", (app_id,))
        cursor.execute("SELECT pet_id FROM applications WHERE id = %s", (app_id,))
        pet_id = cursor.fetchone()[0]
        cursor.execute("UPDATE pets SET status = 'Adopted' WHERE id = %s", (pet_id,))
        conn.commit(); cursor.close(); conn.close()
        flash("Adoption finalized!", "success")
        return redirect(url_for('user_dashboard'))
    except: return redirect(url_for('user_dashboard'))

@app.route('/pets')
def pet_service():
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM pets WHERE status = 'Available'"; params = []
        if request.args.get('search_name'): query += " AND (name LIKE %s OR breed LIKE %s)"; params.extend([f"%{request.args.get('search_name')}%"]*2)
        if request.args.get('category'): query += " AND category = %s"; params.append(request.args.get('category'))
        if request.args.get('location'): query += " AND location LIKE %s"; params.append(f"%{request.args.get('location')}%")
        cursor.execute(query, params); pets = cursor.fetchall()
        cursor.close(); conn.close()
        return render_template('pets.html', pets=pets, available_pets_count=len(pets), successful_adoptions_count=5000)
    except: return render_template('pets.html', pets=[])

@app.route('/pet/<int:pet_id>')
@login_required
def pet_details(pet_id):
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pets WHERE id = %s", (pet_id,)); pet = cursor.fetchone()
        cursor.close(); conn.close()
        return render_template('pet_details.html', pet=pet)
    except: return redirect(url_for('pet_service'))

@app.route('/journey/<int:pet_id>')
@login_required
def adoption_journey(pet_id):
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pets WHERE id = %s", (pet_id,)); pet = cursor.fetchone()
        cursor.close(); conn.close()
        return render_template('adoption_journey.html', pet=pet)
    except: return redirect(url_for('pet_service'))

@app.route('/apply/<int:pet_id>')
@login_required
def apply_form(pet_id):
    try:
        conn = get_db_connection(); cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pets WHERE id = %s", (pet_id,)); pet = cursor.fetchone()
        cursor.close(); conn.close()
        return render_template('apply.html', pet=pet)
    except: return redirect(url_for('pet_service'))

@app.route('/submit-application/<int:pet_id>', methods=['POST'])
@login_required
def submit_application(pet_id):
    try:
        conn = get_db_connection(); cursor = conn.cursor()
        cursor.execute("INSERT INTO applications (pet_id, user_id, full_name, email, phone, address) VALUES (%s, %s, %s, %s, %s, %s)", (pet_id, session['user_id'], request.form.get('full_name'), request.form.get('email'), request.form.get('phone'), request.form.get('address')))
        cursor.execute("UPDATE pets SET status = 'Pending' WHERE id = %s", (pet_id,))
        conn.commit(); cursor.close(); conn.close()
        return render_template('success_page.html', application_id=''.join(random.choices(string.ascii_uppercase + string.digits, k=6)), pet_name="your new friend")
    except: return redirect(url_for('home'))

@app.route('/shelters')
def shelters_page():
    return render_template('shelters.html', shelters=[])

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__':
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from models import db, User, WasteRequest

app = Flask(__name__)
app.secret_key = 'secretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///waste.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# Home Page
@app.route('/')
def index():
    return render_template('index.html')

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            return render_template('register.html', error="Username already taken.")

        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))

    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
    return render_template('login.html')

# Admin Login
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'admin' and password == 'admin123':
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
    return render_template('admin_login.html')

# User Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

# Waste Pickup Request
@app.route('/request', methods=['GET', 'POST'])
def waste_request():
    if request.method == 'POST':
        name = request.form['name']
        waste_type = request.form['waste_type']
        address = request.form['address']
        req = WasteRequest(name=name, waste_type=waste_type, address=address)
        db.session.add(req)
        db.session.commit()
        return redirect(url_for('dashboard'))
    return render_template('request.html')

# Admin Dashboard
@app.route('/admin_dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect('/admin')
    requests = WasteRequest.query.all()
    return render_template('admin_dashboard.html', requests=requests)

# Accept Request
@app.route('/admin/approve/<int:request_id>', methods=['POST'])
def approve_request(request_id):
    if not session.get('admin'):
        return redirect('/admin')
    request_entry = WasteRequest.query.get(request_id)
    if request_entry:
        request_entry.status = 'Accepted'
        db.session.commit()
    return redirect('/admin_dashboard')

# Decline Request
@app.route('/admin/decline/<int:request_id>', methods=['POST'])
def decline_request(request_id):
    if not session.get('admin'):
        return redirect('/admin')
    request_entry = WasteRequest.query.get(request_id)
    if request_entry:
        request_entry.status = 'Declined'
        db.session.commit()
    return redirect('/admin_dashboard')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# Run the app
if __name__ == '__main__':
    app.run(debug=True)

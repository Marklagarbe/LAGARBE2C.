import os
from flask import Flask, render_template, redirect, request, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy

# -------------------- FLASK CONFIG --------------------
app = Flask(__name__)
app.secret_key = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///filipinos_food.sqlite3'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------- DATABASE MODELS --------------------
class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    useremail = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(10), nullable=False)  # 'admin' or 'user'

class Food(db.Model):
    __tablename__ = 'food'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    image_url = db.Column(db.String(255), nullable=False)

# -------------------- HOME PAGE --------------------
@app.route('/')
def index():
    foods = Food.query.all()
    return render_template('index.html', foods=foods)

# -------------------- REGISTER --------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        useremail = request.form['email']
        password = request.form['password']
        role = request.form['role']

        if User.query.filter_by(useremail=useremail).first():
            flash('Email already exists!', 'danger')
            return redirect(url_for('register'))

        new_user = User(useremail=useremail, password=password, type=role)
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

# -------------------- LOGIN --------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        useremail = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(useremail=useremail, password=password).first()

        if user:
            session['user_id'] = user.id
            session['user_type'] = user.type
            flash('Welcome back!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'danger')
            return redirect(url_for('login'))
    return render_template('login.html')

# -------------------- LOGOUT --------------------
@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

# -------------------- DASHBOARD --------------------
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        flash('Please log in first.', 'danger')
        return redirect(url_for('login'))

    foods = Food.query.all()
    user_type = session.get('user_type')
    return render_template('dashboard.html', foods=foods, user_type=user_type)

# -------------------- ADD FOOD (ADMIN ONLY) --------------------
@app.route('/add_food', methods=['GET', 'POST'])
def add_food():
    if 'user_type' not in session or session['user_type'] != 'admin':
        flash('Access denied: Admins only!', 'danger')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        name = request.form['name']
        description = request.form['description']
        image_url = request.form['image_url']

        new_food = Food(name=name, description=description, image_url=image_url)
        db.session.add(new_food)
        db.session.commit()
        flash('New food added successfully!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('addfood.html')

# -------------------- EDIT FOOD (ADMIN ONLY) --------------------
@app.route('/edit_food/<int:id>', methods=['GET', 'POST'])
def edit_food(id):
    if 'user_type' not in session or session['user_type'] != 'admin':
        flash('Access denied: Admins only!', 'danger')
        return redirect(url_for('dashboard'))

    food = Food.query.get_or_404(id)
    if request.method == 'POST':
        food.name = request.form['name']
        food.description = request.form['description']
        food.image_url = request.form['image_url']
        db.session.commit()
        flash('Food updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('editfood.html', food=food)

# -------------------- DELETE FOOD (ADMIN ONLY) --------------------
@app.route('/delete_food/<int:id>')
def delete_food(id):
    if 'user_type' not in session or session['user_type'] != 'admin':
        flash('Access denied: Admins only!', 'danger')
        return redirect(url_for('dashboard'))

    food = Food.query.get_or_404(id)
    db.session.delete(food)
    db.session.commit()
    flash('Food deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

# -------------------- MAIN --------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

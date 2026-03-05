from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'supersecretkey123')

# Database config — uses DATABASE_URL env var on Render, else local MySQL
database_url = os.environ.get('DATABASE_URL', 'mysql+pymysql://root:password@localhost/supermarket_db')
app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ─────────────────────────── MODELS ───────────────────────────

class User(db.Model):
    __tablename__ = 'users'
    id       = db.Column(db.Integer, primary_key=True)
    name     = db.Column(db.String(100), nullable=False)
    email    = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created  = db.Column(db.DateTime, default=datetime.utcnow)
    orders   = db.relationship('Order', backref='customer', lazy=True)


class Category(db.Model):
    __tablename__ = 'categories'
    id       = db.Column(db.Integer, primary_key=True)
    name     = db.Column(db.String(80), unique=True, nullable=False)
    icon     = db.Column(db.String(50), default='🛒')
    products = db.relationship('Product', backref='category', lazy=True)


class Product(db.Model):
    __tablename__ = 'products'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price       = db.Column(db.Float, nullable=False)
    stock       = db.Column(db.Integer, default=0)
    image_url   = db.Column(db.String(300), default='https://placehold.co/300x200/e8f5e9/2e7d32?text=Product')
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    created     = db.Column(db.DateTime, default=datetime.utcnow)


class Order(db.Model):
    __tablename__ = 'orders'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total      = db.Column(db.Float, nullable=False)
    status     = db.Column(db.String(30), default='Pending')
    created    = db.Column(db.DateTime, default=datetime.utcnow)
    items      = db.relationship('OrderItem', backref='order', lazy=True)


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id         = db.Column(db.Integer, primary_key=True)
    order_id   = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity   = db.Column(db.Integer, nullable=False)
    price      = db.Column(db.Float, nullable=False)
    product    = db.relationship('Product')


# ─────────────────────────── HELPERS ───────────────────────────

def seed_db():
    """Seed initial data if DB is empty."""
    if Category.query.first():
        return
    cats = [
        Category(name='Fruits & Vegetables', icon='🥦'),
        Category(name='Dairy & Eggs',        icon='🥛'),
        Category(name='Meat & Seafood',      icon='🥩'),
        Category(name='Bakery',              icon='🍞'),
        Category(name='Beverages',           icon='🧃'),
        Category(name='Snacks',              icon='🍿'),
    ]
    db.session.add_all(cats)
    db.session.flush()

    products = [
        Product(name='Organic Apples',   price=2.99, stock=50, category_id=cats[0].id,
                description='Fresh organic apples, 1kg bag.',
                image_url='https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400&h=300&fit=crop'),
        Product(name='Bananas',          price=1.49, stock=80, category_id=cats[0].id,
                description='Ripe yellow bananas, bunch of 6.',
                image_url='https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&h=300&fit=crop'),
        Product(name='Whole Milk',       price=1.99, stock=40, category_id=cats[1].id,
                description='Fresh whole milk, 1 litre.',
                image_url='https://images.unsplash.com/photo-1563636619-e9143da7973b?w=400&h=300&fit=crop'),
        Product(name='Free-Range Eggs',  price=3.49, stock=60, category_id=cats[1].id,
                description='12 free-range eggs.',
                image_url='https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400&h=300&fit=crop'),
        Product(name='Chicken Breast',   price=6.99, stock=30, category_id=cats[2].id,
                description='Boneless chicken breast, 500g.',
                image_url='https://images.unsplash.com/photo-1604503468506-a8da13d82791?w=400&h=300&fit=crop'),
        Product(name='Sourdough Bread',  price=3.99, stock=25, category_id=cats[3].id,
                description='Artisan sourdough loaf.',
                image_url='https://images.unsplash.com/photo-1585478259715-876acc5be8eb?w=400&h=300&fit=crop'),
        Product(name='Orange Juice',     price=2.49, stock=45, category_id=cats[4].id,
                description='100% pure orange juice, 1L.',
                image_url='https://images.unsplash.com/photo-1621506289937-a8e4df240d0b?w=400&h=300&fit=crop'),
        Product(name='Potato Chips',     price=1.99, stock=70, category_id=cats[5].id,
                description='Classic salted potato chips, 150g.',
                image_url='https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400&h=300&fit=crop'),
    ]
    db.session.add_all(products)

    admin = User(name='Admin', email='admin@supermart.com',
                 password=generate_password_hash('admin123'), is_admin=True)
    db.session.add(admin)
    db.session.commit()
    print("✅ DB seeded.")


# ─────────────────────────── AUTH ROUTES ───────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name     = request.form['name']
        email    = request.form['email']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('register'))
        user = User(name=name, email=email,
                    password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']
        user     = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id']   = user.id
            session['user_name'] = user.name
            session['is_admin']  = user.is_admin
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(url_for('admin_dashboard') if user.is_admin else url_for('index'))
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# ─────────────────────────── SHOP ROUTES ───────────────────────────

@app.route('/')
def index():
    categories = Category.query.all()
    featured   = Product.query.filter(Product.stock > 0).limit(8).all()
    return render_template('index.html', categories=categories, featured=featured)


@app.route('/shop')
def shop():
    cat_id  = request.args.get('category', type=int)
    search  = request.args.get('q', '')
    query   = Product.query.filter(Product.stock > 0)
    if cat_id:
        query = query.filter_by(category_id=cat_id)
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))
    products   = query.all()
    categories = Category.query.all()
    return render_template('shop.html', products=products, categories=categories,
                           selected_cat=cat_id, search=search)


@app.route('/product/<int:pid>')
def product_detail(pid):
    product = Product.query.get_or_404(pid)
    related = Product.query.filter_by(category_id=product.category_id)\
                           .filter(Product.id != pid).limit(4).all()
    return render_template('product_detail.html', product=product, related=related)


# ─────────────────────────── CART (session-based) ───────────────────────────

def get_cart():
    return session.get('cart', {})

def save_cart(cart):
    session['cart'] = cart
    session.modified = True


@app.route('/cart/add/<int:pid>', methods=['POST'])
def add_to_cart(pid):
    qty  = int(request.form.get('qty', 1))
    cart = get_cart()
    cart[str(pid)] = cart.get(str(pid), 0) + qty
    save_cart(cart)
    flash('Item added to cart!', 'success')
    return redirect(request.referrer or url_for('shop'))


@app.route('/cart/remove/<int:pid>')
def remove_from_cart(pid):
    cart = get_cart()
    cart.pop(str(pid), None)
    save_cart(cart)
    return redirect(url_for('view_cart'))


@app.route('/cart')
def view_cart():
    cart     = get_cart()
    items    = []
    subtotal = 0
    for pid, qty in cart.items():
        p = Product.query.get(int(pid))
        if p:
            items.append({'product': p, 'qty': qty, 'line_total': p.price * qty})
            subtotal += p.price * qty
    return render_template('cart.html', items=items, subtotal=subtotal)


@app.route('/cart/update', methods=['POST'])
def update_cart():
    cart = get_cart()
    for key, val in request.form.items():
        if key.startswith('qty_'):
            pid = key.split('_')[1]
            qty = int(val)
            if qty > 0:
                cart[pid] = qty
            else:
                cart.pop(pid, None)
    save_cart(cart)
    return redirect(url_for('view_cart'))


# ─────────────────────────── CHECKOUT ───────────────────────────

@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        flash('Please log in to checkout.', 'warning')
        return redirect(url_for('login'))
    cart = get_cart()
    if not cart:
        flash('Your cart is empty.', 'info')
        return redirect(url_for('shop'))

    if request.method == 'POST':
        total = 0
        order = Order(user_id=session['user_id'], total=0)
        db.session.add(order)
        db.session.flush()
        for pid, qty in cart.items():
            p = Product.query.get(int(pid))
            if p and p.stock >= qty:
                line = p.price * qty
                total += line
                db.session.add(OrderItem(order_id=order.id, product_id=p.id,
                                         quantity=qty, price=p.price))
                p.stock -= qty
        order.total = total
        db.session.commit()
        session['cart'] = {}
        flash(f'Order #{order.id} placed successfully! 🎉', 'success')
        return redirect(url_for('order_detail', oid=order.id))

    items    = []
    subtotal = 0
    for pid, qty in cart.items():
        p = Product.query.get(int(pid))
        if p:
            items.append({'product': p, 'qty': qty, 'line_total': p.price * qty})
            subtotal += p.price * qty
    return render_template('checkout.html', items=items, subtotal=subtotal)


@app.route('/orders')
def my_orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    orders = Order.query.filter_by(user_id=session['user_id'])\
                        .order_by(Order.created.desc()).all()
    return render_template('orders.html', orders=orders)


@app.route('/orders/<int:oid>')
def order_detail(oid):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    order = Order.query.get_or_404(oid)
    if order.user_id != session['user_id'] and not session.get('is_admin'):
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    return render_template('order_detail.html', order=order)


# ─────────────────────────── ADMIN ROUTES ───────────────────────────

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            flash('Admin access required.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated


@app.route('/admin')
@admin_required
def admin_dashboard():
    total_products = Product.query.count()
    total_orders   = Order.query.count()
    total_users    = User.query.count()
    revenue        = db.session.query(db.func.sum(Order.total)).scalar() or 0
    recent_orders  = Order.query.order_by(Order.created.desc()).limit(5).all()
    return render_template('admin/dashboard.html',
                           total_products=total_products,
                           total_orders=total_orders,
                           total_users=total_users,
                           revenue=revenue,
                           recent_orders=recent_orders)


@app.route('/admin/products')
@admin_required
def admin_products():
    products = Product.query.all()
    return render_template('admin/products.html', products=products)


@app.route('/admin/products/add', methods=['GET', 'POST'])
@admin_required
def admin_add_product():
    categories = Category.query.all()
    if request.method == 'POST':
        p = Product(
            name        = request.form['name'],
            description = request.form['description'],
            price       = float(request.form['price']),
            stock       = int(request.form['stock']),
            image_url   = request.form['image_url'],
            category_id = int(request.form['category_id'])
        )
        db.session.add(p)
        db.session.commit()
        flash('Product added!', 'success')
        return redirect(url_for('admin_products'))
    return render_template('admin/product_form.html', categories=categories, product=None)


@app.route('/admin/products/edit/<int:pid>', methods=['GET', 'POST'])
@admin_required
def admin_edit_product(pid):
    product    = Product.query.get_or_404(pid)
    categories = Category.query.all()
    if request.method == 'POST':
        product.name        = request.form['name']
        product.description = request.form['description']
        product.price       = float(request.form['price'])
        product.stock       = int(request.form['stock'])
        product.image_url   = request.form['image_url']
        product.category_id = int(request.form['category_id'])
        db.session.commit()
        flash('Product updated!', 'success')
        return redirect(url_for('admin_products'))
    return render_template('admin/product_form.html', categories=categories, product=product)


@app.route('/admin/products/delete/<int:pid>', methods=['POST'])
@admin_required
def admin_delete_product(pid):
    product = Product.query.get_or_404(pid)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted.', 'info')
    return redirect(url_for('admin_products'))


@app.route('/admin/orders')
@admin_required
def admin_orders():
    orders = Order.query.order_by(Order.created.desc()).all()
    return render_template('admin/orders.html', orders=orders)


@app.route('/admin/orders/update/<int:oid>', methods=['POST'])
@admin_required
def admin_update_order(oid):
    order        = Order.query.get_or_404(oid)
    order.status = request.form['status']
    db.session.commit()
    flash('Order status updated.', 'success')
    return redirect(url_for('admin_orders'))


# ─────────────────────────── CONTEXT PROCESSOR ───────────────────────────

@app.context_processor
def cart_count():
    cart  = session.get('cart', {})
    count = sum(cart.values())
    return dict(cart_count=count)


# ─────────────────────────── ENTRY POINT ───────────────────────────

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_db()
    app.run(debug=True)

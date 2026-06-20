from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from sqlalchemy import func
from datetime import datetime
from app import db
from app.models import Product, Order, OrderItem
import json

# Setup Flask Blueprint
main_bp = Blueprint('main', __name__)

# Setup global categories list for easy sidebar/filtering access
CATEGORIES = ["Electronics", "Clothing", "Home & Kitchen", "Books"]

def get_cart_details():
    """
    Helper function to process and calculate shopping cart items and totals.
    Uses Flask session to persist cart data.
    """
    cart = session.get('cart', {})
    cart_items = []
    total_amount = 0.0
    total_quantity = 0

    for product_id_str, quantity in cart.items():
        try:
            product_id = int(product_id_str)
            product = Product.query.get(product_id)
            if product:
                subtotal = product.price * quantity
                total_amount += subtotal
                total_quantity += quantity
                cart_items.append({
                    'product': product,
                    'quantity': quantity,
                    'subtotal': subtotal
                })
        except ValueError:
            continue

    return cart_items, total_amount, total_quantity


@main_bp.app_context_processor
def inject_global_data():
    """
    Inject categories and cart quantity globally into all templates.
    """
    _, _, cart_count = get_cart_details()
    return {
        'all_categories': CATEGORIES,
        'cart_count': cart_count
    }


# ==========================================
# 1. Product Catalog & Main Routes
# ==========================================

@main_bp.route('/')
def index():
    """
    Home page. Displays featured products and category banners.
    """
    # Fetch 4 latest products as featured items
    featured_products = Product.query.order_by(Product.created_at.desc()).limit(4).all()
    return render_template('index.html', featured_products=featured_products)


@main_bp.route('/products')
def products():
    """
    Product Catalog. Supports searching and category filtering.
    """
    query = Product.query
    
    # Category Filter
    selected_category = request.args.get('category')
    if selected_category and selected_category in CATEGORIES:
        query = query.filter_by(category=selected_category)
        
    # Search Filter
    search_query = request.args.get('search')
    if search_query:
        query = query.filter(Product.name.like(f"%{search_query}%") | Product.description.like(f"%{search_query}%"))
        
    products_list = query.order_by(Product.name).all()
    
    return render_template('products.html', 
                           products=products_list, 
                           selected_category=selected_category, 
                           search_query=search_query)


@main_bp.route('/products/<int:product_id>')
def product_detail(product_id):
    """
    Detailed page for a single product.
    """
    product = Product.query.get_or_404(product_id)
    # Fetch related products in the same category (excluding current)
    related_products = Product.query.filter(Product.category == product.category, Product.id != product.id).limit(4).all()
    return render_template('product_detail.html', product=product, related_products=related_products)


# ==========================================
# 2. Shopping Cart Routes
# ==========================================

@main_bp.route('/cart')
def cart():
    """
    View current shopping cart items and totals.
    """
    cart_items, total_amount, _ = get_cart_details()
    return render_template('cart.html', cart_items=cart_items, total_amount=total_amount)


@main_bp.route('/cart/add/<int:product_id>', methods=['POST'])
def cart_add(product_id):
    """
    Add a product (with specific quantity) to the cart.
    """
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get('quantity', 1))
    
    if quantity < 1:
        quantity = 1
        
    cart = session.get('cart', {})
    
    product_id_str = str(product_id)
    if product_id_str in cart:
        cart[product_id_str] += quantity
    else:
        cart[product_id_str] = quantity
        
    session['cart'] = cart
    session.modified = True
    
    flash(f"Added {quantity} x '{product.name}' to your cart!", "success")
    return redirect(request.referrer or url_for('main.products'))


@main_bp.route('/cart/update/<int:product_id>', methods=['POST'])
def cart_update(product_id):
    """
    Update quantity of a product in the cart.
    """
    quantity = int(request.form.get('quantity', 1))
    cart = session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        if quantity <= 0:
            cart.pop(product_id_str)
            flash("Item removed from cart.", "info")
        else:
            cart[product_id_str] = quantity
            flash("Cart updated successfully.", "success")
            
        session['cart'] = cart
        session.modified = True
        
    return redirect(url_for('main.cart'))


@main_bp.route('/cart/remove/<int:product_id>')
def cart_remove(product_id):
    """
    Remove a product completely from the cart.
    """
    cart = session.get('cart', {})
    product_id_str = str(product_id)
    
    if product_id_str in cart:
        cart.pop(product_id_str)
        session['cart'] = cart
        session.modified = True
        flash("Item removed from cart.", "info")
        
    return redirect(url_for('main.cart'))


# ==========================================
# 3. Checkout Route
# ==========================================

@main_bp.route('/checkout', methods=['GET', 'POST'])
def checkout():
    """
    Checkout page displaying order summary and taking customer details.
    """
    cart_items, total_amount, _ = get_cart_details()
    
    if not cart_items:
        flash("Your cart is empty! Add products before checking out.", "warning")
        return redirect(url_for('main.products'))
        
    if request.method == 'POST':
        customer_name = request.form.get('name')
        customer_email = request.form.get('email')
        
        if not customer_name or not customer_email:
            flash("Please enter both Name and Email.", "danger")
            return redirect(url_for('main.checkout'))
            
        try:
            # 1. Save new Order to database
            new_order = Order(
                customer_name=customer_name,
                customer_email=customer_email,
                total_amount=total_amount
            )
            db.session.add(new_order)
            db.session.flush() # Flush to populate order ID for order items
            
            # 2. Save each item as an OrderItem
            for item in cart_items:
                order_item = OrderItem(
                    order_id=new_order.id,
                    product_id=item['product'].id,
                    quantity=item['quantity'],
                    price=item['product'].price
                )
                db.session.add(order_item)
                
            # 3. Commit order transaction
            db.session.commit()
            
            # 4. Clear shopping cart from session
            session.pop('cart', None)
            
            flash(f"Thank you, {customer_name}! Your order has been placed successfully.", "success")
            return redirect(url_for('main.index'))
            
        except Exception as e:
            db.session.rollback()
            flash("An error occurred while processing your order. Please try again.", "danger")
            # Log error
            print(f"Checkout Error: {e}")
            
    return render_template('checkout.html', cart_items=cart_items, total_amount=total_amount)


# ==========================================
# 4. Dashboard & Analytics Routes
# ==========================================

@main_bp.route('/dashboard')
def dashboard():
    """
    E-Commerce Admin Dashboard. Shows simple KPIs and list of products for CRUD.
    """
    # 1. Aggregate Statistics
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_revenue_query = db.session.query(func.sum(Order.total_amount)).scalar()
    total_revenue = round(total_revenue_query, 2) if total_revenue_query else 0.0
    
    # Calculate Total Unique Categories currently present in products
    total_categories = db.session.query(func.count(func.distinct(Product.category))).scalar() or 0

    # 2. Fetch all products for CRUD table list
    all_products = Product.query.order_by(Product.name).all()

    # 3. Chart Data Generation:
    # A. Products by Category (Doughnut Chart)
    category_counts = db.session.query(
        Product.category, func.count(Product.id)
    ).group_by(Product.category).all()
    
    chart_categories = []
    chart_category_counts = []
    for cat, count in category_counts:
        chart_categories.append(cat)
        chart_category_counts.append(count)
        
    # B. Orders Overview (Line/Bar Chart) - Sales over time (last 10 entries)
    orders_by_date = db.session.query(
        func.strftime('%Y-%m-%d', Order.created_at).label('order_date'),
        func.sum(Order.total_amount).label('daily_revenue'),
        func.count(Order.id).label('order_count')
    ).group_by('order_date').order_by('order_date').limit(10).all()

    chart_dates = []
    chart_revenues = []
    chart_order_counts = []
    for row in orders_by_date:
        chart_dates.append(row[0])
        chart_revenues.append(round(row[1], 2))
        chart_order_counts.append(row[2])

    # Package as JSON for injecting safely into Javascript in HTML
    chart_data = {
        'categories': chart_categories,
        'category_counts': chart_category_counts,
        'dates': chart_dates,
        'revenues': chart_revenues,
        'order_counts': chart_order_counts
    }

    return render_template('dashboard.html',
                           total_products=total_products,
                           total_orders=total_orders,
                           total_revenue=total_revenue,
                           total_categories=total_categories,
                           products=all_products,
                           chart_data_json=json.dumps(chart_data))


# ==========================================
# 5. Product Management CRUD Routes
# ==========================================

@main_bp.route('/dashboard/products/add', methods=['GET', 'POST'])
def add_product():
    """
    Admin route to add a new product using an external Image URL.
    """
    if request.method == 'POST':
        name = request.form.get('name')
        price = request.form.get('price')
        category = request.form.get('category')
        image_url = request.form.get('image_url')
        description = request.form.get('description')

        if not name or not price or not category:
            flash("Product Name, Price, and Category are required.", "danger")
            return redirect(url_for('main.add_product'))

        try:
            new_product = Product(
                name=name,
                price=float(price),
                category=category,
                image_url=image_url or 'https://images.unsplash.com/photo-1531403009284-440f080d1e12?w=500&auto=format&fit=crop&q=60',  # default placeholder URL
                description=description
            )
            db.session.add(new_product)
            db.session.commit()
            flash(f"Product '{name}' added successfully!", "success")
            return redirect(url_for('main.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash("Error creating product. Please verify inputs.", "danger")
            print(f"Create Product Error: {e}")

    return render_template('add_product.html', categories=CATEGORIES)


@main_bp.route('/dashboard/products/edit/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    """
    Admin route to edit an existing product details.
    """
    product = Product.query.get_or_404(product_id)

    if request.method == 'POST':
        name = request.form.get('name')
        price = request.form.get('price')
        category = request.form.get('category')
        image_url = request.form.get('image_url')
        description = request.form.get('description')

        if not name or not price or not category:
            flash("Product Name, Price, and Category are required.", "danger")
            return redirect(url_for('main.edit_product', product_id=product_id))

        try:
            product.name = name
            product.price = float(price)
            product.category = category
            product.image_url = image_url or 'https://images.unsplash.com/photo-1531403009284-440f080d1e12?w=500&auto=format&fit=crop&q=60'
            product.description = description
            
            db.session.commit()
            flash(f"Product '{name}' updated successfully!", "success")
            return redirect(url_for('main.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash("Error updating product. Please verify inputs.", "danger")
            print(f"Update Product Error: {e}")

    return render_template('edit_product.html', product=product, categories=CATEGORIES)


@main_bp.route('/dashboard/products/delete/<int:product_id>', methods=['POST'])
def delete_product(product_id):
    """
    Admin route to delete a product.
    """
    product = Product.query.get_or_404(product_id)
    try:
        name = product.name
        db.session.delete(product)
        db.session.commit()
        flash(f"Product '{name}' deleted successfully.", "success")
    except Exception as e:
        db.session.rollback()
        flash("Error deleting product. It might be linked to existing order transactions.", "danger")
        print(f"Delete Product Error: {e}")

    return redirect(url_for('main.dashboard'))

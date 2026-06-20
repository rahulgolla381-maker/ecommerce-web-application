from datetime import datetime
from app import db

class Product(db.Model):
    """
    Product Model representing the inventory items.
    """
    __tablename__ = 'products'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    price = db.Column(db.Float, nullable=False)
    category = db.Column(db.String(50), nullable=False)
    image_url = db.Column(db.String(500), nullable=True)  # Using longer string length to support external image URLs
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship back-link to order items
    order_items = db.relationship('OrderItem', backref='product', lazy=True)

    def __repr__(self):
        return f"<Product {self.name} - ${self.price}>"


class Order(db.Model):
    """
    Order Model representing customer checkout purchases.
    """
    __tablename__ = 'orders'

    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    customer_email = db.Column(db.String(100), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # One-to-many relationship with OrderItem
    # Cascades deletion: deleting an order will automatically delete its items
    items = db.relationship('OrderItem', backref='order', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Order {self.id} by {self.customer_name} - ${self.total_amount}>"


class OrderItem(db.Model):
    """
    OrderItem Model representing individual product items within an Order.
    """
    __tablename__ = 'order_items'

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    price = db.Column(db.Float, nullable=False)  # Stores the price at the time of purchase

    def __repr__(self):
        return f"<OrderItem Product ID: {self.product_id}, Qty: {self.quantity}>"

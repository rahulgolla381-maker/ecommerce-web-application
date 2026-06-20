import os
from datetime import datetime, timedelta
from app import create_app, db
from app.models import Product, Order, OrderItem

def seed_database():
    app = create_app()
    with app.app_context():
        # Clear existing data to avoid duplication during seeding
        print("Clearing existing data...")
        OrderItem.query.delete()
        Order.query.delete()
        Product.query.delete()
        db.session.commit()

        print("Seeding sample products...")
        # 10 Sample products across 4 categories
        sample_products = [
            Product(
                name="Aura Wireless Noise-Cancelling Headphones",
                description="Experience high-fidelity audio with active noise-cancellation, 40-hour battery life, and comfortable memory foam ear cups.",
                price=199.99,
                category="Electronics",
                image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="AeroFit Mechanical Gaming Keyboard",
                description="Premium mechanical gaming keyboard featuring tactical brown switches, customizable RGB backlighting, and a solid aluminum frame.",
                price=89.99,
                category="Electronics",
                image_url="https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="SmartWatch Pro Series 5",
                description="Stay connected and active. Track heart rate, sleep cycles, workouts, and receive notifications with 7-day battery life.",
                price=149.50,
                category="Electronics",
                image_url="https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="Classic Wool Blend Trench Coat",
                description="Elegant double-breasted trench coat crafted from a warm wool blend, perfect for winter layers. Features adjustable belt.",
                price=120.00,
                category="Clothing",
                image_url="https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="Urban Nomad Canvas Backpack",
                description="Durable water-resistant canvas backpack equipped with a padded laptop compartment and multiple utility organizational pockets.",
                price=45.99,
                category="Clothing",
                image_url="https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="Breathable Mesh running Shoes",
                description="Ultra-lightweight running sneakers with responsive cushioning soles and breathability mesh styling for peak workouts.",
                price=65.00,
                category="Clothing",
                image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="Minimalist Ceramic Coffee Dripper",
                description="Artisan ceramic pour-over coffee brewer, designed for clean extraction of coffee grounds. Dishwasher safe.",
                price=24.99,
                category="Home & Kitchen",
                image_url="https://images.unsplash.com/photo-1514432324607-a09d9b4aefdd?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="Stainless Steel Chef's Knife",
                description="Professional 8-inch high-carbon stainless steel knife with ergonomic handle. Extremely sharp and balanced.",
                price=39.95,
                category="Home & Kitchen",
                image_url="https://images.unsplash.com/photo-1593113598332-cd288d649433?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="The Algorithmic Mind: Introduction to AI",
                description="A foundational textbook detailing algorithmic paradigms, machine learning models, and the ethics of modern intelligence.",
                price=55.00,
                category="Books",
                image_url="https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=500&auto=format&fit=crop&q=60"
            ),
            Product(
                name="Gourmet Baking Recipes Handbook",
                description="A collection of 100 sweet and savory recipes for beginner-to-advanced bakers, featuring full-page illustrations.",
                price=19.99,
                category="Books",
                image_url="https://images.unsplash.com/photo-1506880018603-83d5b814b5a6?w=500&auto=format&fit=crop&q=60"
            )
        ]

        for prod in sample_products:
            db.session.add(prod)
        db.session.flush() # Populate IDs for linking in orders

        print("Seeding sample orders and order items...")
        # 5 Sample Orders with different customer details and dates (past few days)
        now = datetime.utcnow()

        orders_data = [
            {
                "customer_name": "Alice Johnson",
                "customer_email": "alice.j@example.com",
                "days_ago": 4,
                "items": [
                    {"product": sample_products[0], "quantity": 1},  # Headphones: $199.99
                    {"product": sample_products[6], "quantity": 2}   # Coffee Dripper: $24.99 * 2 = $49.98
                ]
            },
            {
                "customer_name": "Bob Smith",
                "customer_email": "bob.smith@example.com",
                "days_ago": 3,
                "items": [
                    {"product": sample_products[3], "quantity": 1},  # Coat: $120.00
                    {"product": sample_products[4], "quantity": 1}   # Backpack: $45.99
                ]
            },
            {
                "customer_name": "Charlie Davis",
                "customer_email": "charlie.d@example.com",
                "days_ago": 2,
                "items": [
                    {"product": sample_products[8], "quantity": 1}   # AI Book: $55.00
                ]
            },
            {
                "customer_name": "Diana Prince",
                "customer_email": "diana@example.com",
                "days_ago": 1,
                "items": [
                    {"product": sample_products[2], "quantity": 1},  # SmartWatch: $149.50
                    {"product": sample_products[1], "quantity": 1},  # Keyboard: $89.99
                    {"product": sample_products[7], "quantity": 2}   # Knife: $39.95 * 2 = $79.90
                ]
            },
            {
                "customer_name": "Evan Wright",
                "customer_email": "evan.w@example.com",
                "days_ago": 0,
                "items": [
                    {"product": sample_products[5], "quantity": 2},  # Shoes: $65.00 * 2 = $130.00
                    {"product": sample_products[9], "quantity": 1}   # Baking Book: $19.99
                ]
            }
        ]

        for o_data in orders_data:
            # Calculate total amount
            total = sum(item["product"].price * item["quantity"] for item in o_data["items"])
            
            new_order = Order(
                customer_name=o_data["customer_name"],
                customer_email=o_data["customer_email"],
                total_amount=round(total, 2),
                created_at=now - timedelta(days=o_data["days_ago"])
            )
            db.session.add(new_order)
            db.session.flush() # Populate order ID

            for item in o_data["items"]:
                order_item = OrderItem(
                    order_id=new_order.id,
                    product_id=item["product"].id,
                    quantity=item["quantity"],
                    price=item["product"].price
                )
                db.session.add(order_item)

        db.session.commit()
        print("Database seeded successfully with 10 products and 5 orders!")

if __name__ == '__main__':
    seed_database()

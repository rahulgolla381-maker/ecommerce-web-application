import unittest
import os
from app import create_app, db
from app.models import Product, Order, OrderItem

class ECommerceTestCase(unittest.TestCase):
    
    def setUp(self):
        """
        Set up a temporary database context for running clean isolated tests.
        """
        self.app = create_app()
        # Override SQLAlchemy database URI to use a temporary in-memory SQLite database
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SECRET_KEY'] = 'test-secret-key'
        
        self.client = self.app.test_client()
        
        # Establish app context and create all tables
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        """
        Clean up database session and tear down database structure.
        """
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_app_startup(self):
        """
        Verify the web app starts and responds successfully on main routes.
        """
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        
        response = self.client.get('/products')
        self.assertEqual(response.status_code, 200)

    def test_product_model_crud(self):
        """
        Test Product database creation, querying, editing, and deletion.
        """
        # Create
        new_prod = Product(
            name="Test Widget",
            description="A test widget description.",
            price=19.99,
            category="Electronics",
            image_url="http://example.com/widget.jpg"
        )
        db.session.add(new_prod)
        db.session.commit()
        
        # Read/Query
        queried_prod = Product.query.filter_by(name="Test Widget").first()
        self.assertIsNotNone(queried_prod)
        self.assertEqual(queried_prod.price, 19.99)
        self.assertEqual(queried_prod.category, "Electronics")
        
        # Update
        queried_prod.price = 24.99
        db.session.commit()
        updated_prod = Product.query.get(queried_prod.id)
        self.assertEqual(updated_prod.price, 24.99)
        
        # Delete
        db.session.delete(updated_prod)
        db.session.commit()
        deleted_prod = Product.query.filter_by(name="Test Widget").first()
        self.assertIsNone(deleted_prod)

    def test_order_and_order_item_creation(self):
        """
        Test that Orders and linked OrderItems are persisted correctly.
        """
        # Add a dummy product
        prod = Product(name="Gizmo", price=10.0, category="Electronics")
        db.session.add(prod)
        db.session.flush()

        # Create Order
        new_order = Order(
            customer_name="Test User",
            customer_email="test@user.com",
            total_amount=20.0
        )
        db.session.add(new_order)
        db.session.flush()

        # Link OrderItem
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=prod.id,
            quantity=2,
            price=prod.price
        )
        db.session.add(order_item)
        db.session.commit()

        # Query and Validate order persistence
        queried_order = Order.query.get(new_order.id)
        self.assertIsNotNone(queried_order)
        self.assertEqual(queried_order.customer_name, "Test User")
        self.assertEqual(len(queried_order.items), 1)
        self.assertEqual(queried_order.items[0].quantity, 2)
        self.assertEqual(queried_order.items[0].price, 10.0)

if __name__ == '__main__':
    unittest.main()

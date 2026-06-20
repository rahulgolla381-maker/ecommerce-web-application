# Full-Stack E-Commerce Web Application

A complete, beginner-to-intermediate level Full-Stack E-Commerce Web Application built using Python Flask, SQLite database, Flask-SQLAlchemy ORM, HTML5, CSS3, Bootstrap 5, Vanilla JavaScript, and Chart.js.

This project is tailored for internship submissions, emphasizing clean codebase structures, complete implementations, and straightforward explanation patterns.

---

## 🚀 Features

### 1. Product Catalog & Discovery
* **Responsive Grid View**: Interactive product cards using Bootstrap 5.
* **Smart Search Bar**: Instantly filter products by typing keywords.
* **Category Filters**: Sidebar navigation to browse specific item categories (Electronics, Clothing, Home & Kitchen, Books).
* **Details page**: Detailed item view showing specs and dynamic related products recommendation slider.

### 2. Transaction Flow (Checkout & Shopping Cart)
* **Session-persistent Shopping Cart**: Cart quantities, addition, updates, and removals persist correctly.
* **Live Price Calculations**: Live updates to subtotal items, free shipping options, and total summaries.
* **Database Persisted Checkout**: Collects basic customer details and writes Order + OrderItems transactions directly to the SQLite database.

### 3. Administration & Analytics Dashboard
* **Metrics Counter Cards**: High-level KPIs showing:
  * Total Products
  * Total Orders
  * Total Revenue
  * Total Categories
* **Double Y-axis Line Chart (Chart.js)**: Visualize business operations representing revenue trends and order counts over time.
* **Product Category Breakdown (Chart.js)**: Visual doughnut chart representation of catalog distribution.
* **Inventory Table**: Full table listing of all products with full CRUD management options (Add, Edit, and Delete).

---

## 📂 Project Structure

```text
ecommerce_app/
├── app/
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── products.html
│   │   ├── product_detail.html
│   │   ├── cart.html
│   │   ├── checkout.html
│   │   ├── dashboard.html
│   │   ├── add_product.html
│   │   └── edit_product.html
│   │
│   ├── static/
│   │   ├── css/style.css
│   │   ├── js/charts.js
│   │   └── images/
│   │
│   ├── __init__.py
│   ├── models.py
│   └── routes.py
│
├── instance/
├── requirements.txt
├── README.md
├── seed.py
├── test_app.py
└── run.py
```

---

## 🛠️ Database Schema (SQLite & Flask-SQLAlchemy)

The application models database tables using SQLAlchemy:

### 1. `Product` Model
* `id` (Integer, Primary Key)
* `name` (String, Required)
* `description` (Text, Optional)
* `price` (Float, Required)
* `category` (String, Required)
* `image_url` (String, Optional)
* `created_at` (DateTime, Default: UTC Now)

### 2. `Order` Model
* `id` (Integer, Primary Key)
* `customer_name` (String, Required)
* `customer_email` (String, Required)
* `total_amount` (Float, Required)
* `created_at` (DateTime, Default: UTC Now)

### 3. `OrderItem` Model
* `id` (Integer, Primary Key)
* `order_id` (Integer, Foreign Key linking `orders.id`)
* `product_id` (Integer, Foreign Key linking `products.id`)
* `quantity` (Integer, Required)
* `price` (Float, Required) — capturing historical price at time of checkout.

---

## 💻 Local Setup & Installation

Follow these steps to run the application on your computer:

### 1. Clone or Copy the Repository
Navigate into the workspace folder containing the code:
```bash
cd ecommerce_app
```

### 2. Create and Activate a Virtual Environment
**On Windows:**
```powershell
python -m venv venv
venv\Scripts\activate
```
**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Seed the Database
To populate the application with 10 sample products, 4 categories, and 5 orders, run:
```bash
python seed.py
```
This will automatically generate the `instance/ecommerce.db` file and write all mock records.

### 5. Running the Application
Start the Flask development server:
```bash
python run.py
```
Open your browser and navigate to: `http://127.0.0.1:5000/`

---

## 🧪 Testing

To run automated checks verifying database models CRUD actions and main route load status:
```bash
python -m unittest test_app.py
```

---

## ☁️ Deployment (Render-ready)

This project is configured to run out-of-the-box on Render:

1. **Create Web Service**: Connect your GitHub repository to Render.
2. **Environment settings**:
   * **Runtime**: `Python`
   * **Build Command**: `pip install -r requirements.txt && python seed.py`
   * **Start Command**: `gunicorn run:app` (Make sure to install `gunicorn` in requirements or modify your start command). Alternatively, you can use:
     `python run.py` (which runs using wait-free parameters setup in `run.py`).
3. Render automatically provisions the environment port and starts the server.

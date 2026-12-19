# LAVENCART
### Your World of Wonderful Finds

LAVENCART is a Django-based e-commerce web application designed to provide users with a convenient and user-friendly online shopping experience. It offers product browsing, category-based filtering, search functionality, shopping cart management, wishlists, secure user authentication, and order tracking.

## Features

- **User Authentication:** User registration, login, and logout.
- **Product Catalogue:** Browse products across multiple categories.
- **Search and Filter:** Search for products and filter them by category.
- **Shopping Cart:** Add products, update quantities, and remove items.
- **Wishlist:** Save and manage favourite products.
- **Checkout:** Enter delivery details and place orders.
- **Stock Management:** Automatically update product stock after successful orders.
- **My Account:** View and update profile information.
- **My Orders:** View order history and individual order details.
- **Product API Integration:** Import sample product data from the DummyJSON API.

## Technologies Used

- Python
- Django
- HTML
- CSS
- SQLite
- Requests
- DummyJSON API
- Git and GitHub

## Project Structure

```text
CodeAlpha_SimpleEcommerceStore/
│
├── ecommerce/
├── core/
├── catalog/
├── cart/
├── wishlist/
├── orders/
├── templates/
├── manage.py
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/lavanyasankar2007-debug/CodeAlpha_SimpleEcommerceStore.git
cd CodeAlpha_SimpleEcommerceStore
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

If PowerShell blocks script execution, run this command first. It applies only to the current terminal session.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```
### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Apply Database Migrations

```bash
python manage.py migrate
```
### 6. Import Sample Products

```bash
python manage.py import_products
```

This command imports sample product information from the DummyJSON API into the database.

### 7. Start the Development Server

```bash
python manage.py runserver
```


Open the application in your browser:

http://127.0.0.1:8000/

## API Integration

LAVENCART integrates the DummyJSON Products API to import sample product information, including product names, descriptions, prices, categories, and images.

**API Endpoint:** https://dummyjson.com/products

Imported prices are converted to INR using a demonstration conversion rate.

## Security

- Django authentication for user accounts.
- CSRF protection for POST requests.
- Login protection for account and order pages.
- Users can access only their own order details.
- Server-side cart quantity and stock validation.

## Project Information

**Project Name:** LAVENCART  
**Internship:** CodeAlpha Full Stack Development Internship  
**Project Type:** E-Commerce Web Application  
**Status:** Completed and tested locally

---

*LAVENCART – Your World of Wonderful Finds.*
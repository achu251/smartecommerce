import os
import sys

# Ensure the app module can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.database import SessionLocal
from app.db.models import Product, User
from app.auth.security import hash_password
from app.auth.roles import UserRole

def seed_products():
    db = SessionLocal()
    
    # 1. Create Admin User
    admin_email = "admin@smartecom.com"
    admin_password = "adminpassword123"
    
    admin_user = db.query(User).filter(User.email == admin_email).first()
    if not admin_user:
        try:
            hashed_pw = hash_password(admin_password)
            new_admin = User(
                name="Admin User",
                email=admin_email,
                password=hashed_pw,
                role=UserRole.ADMIN.value
            )
            db.add(new_admin)
            db.commit()
            print(f"✅ Admin user created successfully!")
            print(f"   Email: {admin_email}")
            print(f"   Password: {admin_password}")
        except Exception as e:
            db.rollback()
            print(f"Error creating admin: {e}")
    else:
        print(f"✅ Admin user already exists! (Email: {admin_email}, Password: {admin_password})")

    # 2. Add Products
    
    products_to_add = [
        {
            "name": "Apple iPhone 15 Pro (128GB)",
            "description": "The latest iPhone 15 Pro with A17 Pro chip, Titanium design, and a stunning Pro camera system.",
            "category": "Mobiles",
            "price": 134900.00,
            "stock": 50,
            "popularity": 5,
            "images": ["https://m.media-amazon.com/images/I/81+GIkwqLIL._SX679_.jpg"]
        },
        {
            "name": "Samsung Galaxy S24 Ultra 5G",
            "description": "Galaxy S24 Ultra with Galaxy AI, 200MP camera, built-in S Pen, and a new Titanium exterior.",
            "category": "Mobiles",
            "price": 129999.00,
            "stock": 35,
            "popularity": 5,
            "images": ["https://m.media-amazon.com/images/I/71CXhVhpM0L._SX679_.jpg"]
        },
        {
            "name": "Sony WH-1000XM5 Wireless Headphones",
            "description": "Industry-leading noise canceling headphones with Auto Noise Canceling Optimizer, 30 hours battery life.",
            "category": "Audio",
            "price": 26990.00,
            "stock": 100,
            "popularity": 4,
            "images": ["https://m.media-amazon.com/images/I/51aXvjzcukL._SX679_.jpg"]
        },
        {
            "name": "Apple MacBook Air M3 (2024)",
            "description": "Supercharged by M3, 13.6-inch Liquid Retina display, 8GB Unified Memory, 256GB SSD Storage.",
            "category": "Laptops",
            "price": 114900.00,
            "stock": 25,
            "popularity": 5,
            "images": ["https://m.media-amazon.com/images/I/71jG+e7roXL._SX679_.jpg"]
        },
        {
            "name": "Nike Men's Air Force 1 '07 Sneakers",
            "description": "Classic Nike Air Force 1 sneakers with a timeless design and exceptional comfort.",
            "category": "Fashion",
            "price": 7495.00,
            "stock": 60,
            "popularity": 4,
            "images": ["https://m.media-amazon.com/images/I/61uFq9Vqf8L._SY695_.jpg"]
        },
        {
            "name": "Adidas Men's Ultraboost 1.0 Running Shoe",
            "description": "High-performance running shoes featuring responsive Boost cushioning and a foot-hugging upper.",
            "category": "Fashion",
            "price": 11899.00,
            "stock": 40,
            "popularity": 4,
            "images": ["https://m.media-amazon.com/images/I/71Y8KIf0EBL._SY695_.jpg"]
        },
        {
            "name": "LG 55-Inch 4K Smart OLED TV",
            "description": "Experience self-lit OLED pixels, perfect black, and infinite contrast with WebOS smart platform.",
            "category": "Electronics",
            "price": 84990.00,
            "stock": 15,
            "popularity": 5,
            "images": ["https://m.media-amazon.com/images/I/81xUe6c5m0L._SX679_.jpg"]
        },
        {
            "name": "Amazon Echo Dot (5th Gen)",
            "description": "Our best-sounding Echo Dot yet, with deeper bass and clearer vocals. Smart speaker with Alexa.",
            "category": "Smart Home",
            "price": 5499.00,
            "stock": 200,
            "popularity": 4,
            "images": ["https://m.media-amazon.com/images/I/81l2aVlsP4L._SX679_.jpg"]
        },
        {
            "name": "Philips Hue White and Color Smart Bulb",
            "description": "Choose from 16 million colors to instantly change the look and atmosphere of your room.",
            "category": "Smart Home",
            "price": 2899.00,
            "stock": 80,
            "popularity": 3,
            "images": ["https://m.media-amazon.com/images/I/51pI-aJ-LGL._SX679_.jpg"]
        },
        {
            "name": "Dyson V15 Detect Absolute Cordless Vacuum",
            "description": "The most powerful, intelligent cordless vacuum. Laser reveals microscopic dust.",
            "category": "Home Appliances",
            "price": 65900.00,
            "stock": 10,
            "popularity": 5,
            "images": ["https://m.media-amazon.com/images/I/51eK25z88zL._SX679_.jpg"]
        }
    ]

    try:
        count = 0
        for p_data in products_to_add:
            # Check if product already exists to avoid duplicates
            exists = db.query(Product).filter(Product.name == p_data["name"]).first()
            if not exists:
                new_product = Product(**p_data)
                db.add(new_product)
                count += 1
        
        db.commit()
        print(f"Successfully added {count} new products!")
    except Exception as e:
        db.rollback()
        print(f"Error seeding products: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_products()

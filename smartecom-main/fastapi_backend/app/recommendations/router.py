from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.database import get_db
from app.db.models import Product, OrderItem, Order, Cart
from app.products.schemas import ProductResponse
from collections import Counter

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)

@router.get("/{user_id}", response_model=list[ProductResponse])
def get_recommendations(user_id: int, db: Session = Depends(get_db)):
    # Get categories from user's orders and cart
    order_items = (
        db.query(OrderItem)
        .join(Order)
        .filter(Order.user_id == user_id)
        .all()
    )
    
    cart_items = (
        db.query(Cart)
        .filter(Cart.user_id == user_id)
        .all()
    )
    
    product_ids = [item.product_id for item in order_items] + [item.product_id for item in cart_items]
    
    if not product_ids:
        # Fallback to trending
        return db.query(Product).order_by(Product.popularity.desc(), Product.average_rating.desc()).limit(10).all()
        
    products = db.query(Product).filter(Product.id.in_(product_ids)).all()
    categories = [p.category for p in products]
    
    if not categories:
        return db.query(Product).order_by(Product.popularity.desc(), Product.average_rating.desc()).limit(10).all()
        
    top_categories = [cat for cat, _ in Counter(categories).most_common(2)]
    
    recommendations = (
        db.query(Product)
        .filter(Product.category.in_(top_categories))
        .filter(~Product.id.in_(product_ids))
        .order_by(Product.popularity.desc(), Product.average_rating.desc())
        .limit(10)
        .all()
    )
    
    # If not enough recommendations, pad with trending
    if len(recommendations) < 10:
        trending = (
            db.query(Product)
            .filter(~Product.id.in_(product_ids + [p.id for p in recommendations]))
            .order_by(Product.popularity.desc(), Product.average_rating.desc())
            .limit(10 - len(recommendations))
            .all()
        )
        recommendations.extend(trending)
        
    return recommendations

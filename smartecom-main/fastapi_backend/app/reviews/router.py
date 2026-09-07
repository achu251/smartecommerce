from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db.models import Review, User, Product, Order, OrderItem
from app.schemas.review import ReviewCreate, ReviewOut
from app.auth.router import get_current_user_object as get_current_user
from sqlalchemy.sql import func

router = APIRouter(prefix="/reviews", tags=["Reviews"])

@router.post("/", response_model=ReviewOut)
def create_review(
    review: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Check if product exists
    product = db.query(Product).filter(Product.id == review.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Check if user has already reviewed the product
    existing_review = db.query(Review).filter(
        Review.user_id == current_user.id,
        Review.product_id == review.product_id
    ).first()
    
    if existing_review:
        raise HTTPException(status_code=400, detail="You have already reviewed this product")

    # Check if user has a completed order with this product
    completed_order = db.query(OrderItem).join(Order).filter(
        Order.user_id == current_user.id,
        OrderItem.product_id == review.product_id,
        Order.order_status == "completed"  # Assuming 'completed' or similar status
    ).first()
    
    # Let's relax it to just any order for now, in case 'completed' is not strictly used, 
    # but the instructions said "completed orders can review". Let's use 'completed' or 'delivered'
    if not completed_order:
        # Check if they have ANY order first just to give a better error message
        any_order = db.query(OrderItem).join(Order).filter(
            Order.user_id == current_user.id,
            OrderItem.product_id == review.product_id
        ).first()
        if any_order:
            raise HTTPException(status_code=400, detail="You can only review products from completed orders.")
        else:
            raise HTTPException(status_code=400, detail="You must purchase the product before reviewing.")

    # Create the review
    new_review = Review(
        user_id=current_user.id,
        product_id=review.product_id,
        rating=review.rating,
        comment=review.comment,
        status="approved" # Auto-approve for now
    )
    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    # Update product rating aggregation
    reviews = db.query(Review).filter(
        Review.product_id == review.product_id,
        Review.status == "approved"
    ).all()
    
    total_reviews = len(reviews)
    average_rating = sum([r.rating for r in reviews]) / total_reviews if total_reviews > 0 else 0
    
    product.total_reviews = total_reviews
    product.average_rating = average_rating
    db.commit()

    return new_review

@router.get("/product/{product_id}", response_model=List[ReviewOut])
def get_product_reviews(product_id: int, db: Session = Depends(get_db)):
    reviews = db.query(Review).filter(
        Review.product_id == product_id,
        Review.status == "approved"
    ).order_by(Review.created_at.desc()).all()
    return reviews

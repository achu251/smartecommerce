from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Product
from app.products.schemas import (
    ProductCreate,
    ProductResponse,
    ProductUpdate,
)


router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


# ============================================================
# GET ALL PRODUCTS + FILTERS
# ============================================================

@router.get(
    "/",
    response_model=list[ProductResponse],
)
def get_products(
    category: Optional[str] = Query(
        default=None,
        description="Filter by category",
    ),
    min_price: Optional[float] = Query(
        default=None,
        description="Minimum price",
    ),
    max_price: Optional[float] = Query(
        default=None,
        description="Maximum price",
    ),
    min_popularity: Optional[int] = Query(
        default=None,
        description="Minimum popularity",
    ),
    in_stock: Optional[bool] = Query(
        default=None,
        description="Filter by stock availability",
    ),
    db: Session = Depends(get_db),
):
    query = db.query(Product)

    # Category
    if category:
        query = query.filter(
            Product.category == category
        )

    # Minimum price
    if min_price is not None:
        query = query.filter(
            Product.price >= min_price
        )

    # Maximum price
    if max_price is not None:
        query = query.filter(
            Product.price <= max_price
        )

    # Popularity
    if min_popularity is not None:
        query = query.filter(
            Product.popularity >= min_popularity
        )

    # Stock availability
    if in_stock is True:
        query = query.filter(
            Product.stock > 0
        )

    elif in_stock is False:
        query = query.filter(
            Product.stock == 0
        )

    # Most popular first
    query = query.order_by(
        Product.popularity.desc()
    )

    return query.all()


# ============================================================
# GET PRODUCTS BY CATEGORY
# ============================================================

@router.get(
    "/category/{category}",
    response_model=list[ProductResponse],
)
def get_products_by_category(
    category: str,
    db: Session = Depends(get_db),
):
    products = (
        db.query(Product)
        .filter(Product.category == category)
        .order_by(Product.popularity.desc())
        .all()
    )

    return products


# ============================================================
# GET TRENDING PRODUCTS
# ============================================================

@router.get(
    "/trending",
    response_model=list[ProductResponse],
)
def get_trending_products(
    db: Session = Depends(get_db),
):
    products = (
        db.query(Product)
        .order_by(Product.popularity.desc(), Product.average_rating.desc())
        .limit(10)
        .all()
    )
    return products


# ============================================================
# GET SIMILAR PRODUCTS
# ============================================================

@router.get(
    "/{product_id}/similar",
    response_model=list[ProductResponse],
)
def get_similar_products(
    product_id: int,
    db: Session = Depends(get_db),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    similar_products = (
        db.query(Product)
        .filter(Product.category == product.category)
        .filter(Product.id != product_id)
        .order_by(Product.popularity.desc())
        .limit(5)
        .all()
    )
    return similar_products


# ============================================================
# GET PRODUCT BY ID
# ============================================================

@router.get(
    "/{product_id}",
    response_model=ProductResponse,
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    return product


# ============================================================
# CREATE PRODUCT
# ============================================================

@router.post(
    "/",
    response_model=ProductResponse,
)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
):
    product = Product(
        name=product_data.name,
        description=product_data.description,
        category=product_data.category,
        price=product_data.price,
        stock=product_data.stock,
        popularity=product_data.popularity,
        images=product_data.images,
    )

    db.add(product)
    db.commit()
    db.refresh(product)

    return product


# ============================================================
# UPDATE PRODUCT
# ============================================================

@router.put(
    "/{product_id}",
    response_model=ProductResponse,
)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    update_data = product_data.model_dump(
        exclude_unset=True
    )

    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product


# ============================================================
# DELETE PRODUCT
# ============================================================

@router.delete(
    "/{product_id}"
)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully"
    }
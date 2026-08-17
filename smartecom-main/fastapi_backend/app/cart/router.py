from decimal import Decimal, ROUND_HALF_UP

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Cart, Product, User

from app.cart.schemas import (
    CartAddRequest,
    CartUpdateRequest,
    CartRemoveRequest,
    CartItemResponse,
    CartResponse,
)

from app.core.config import JWT_SECRET_KEY


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/cart",
    tags=["Cart"],
)

security = HTTPBearer()


# ============================================================
# GET CURRENT USER FROM JWT
# ============================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=["HS256"],
        )

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token: user ID missing",
            )

        try:
            user_id = int(user_id)
        except (ValueError, TypeError):
            raise HTTPException(
                status_code=401,
                detail="Invalid authentication token: invalid user ID",
            )

        user = (
            db.query(User)
            .filter(User.id == user_id)
            .first()
        )

        if not user:
            raise HTTPException(
                status_code=401,
                detail="User not found",
            )

        return user

    except JWTError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        )


# ============================================================
# CART CALCULATION
# ============================================================

def build_cart_response(
    user_id: int,
    db: Session,
):
    cart_items = (
        db.query(Cart)
        .filter(Cart.user_id == user_id)
        .all()
    )

    items = []

    cart_total = Decimal("0.00")
    total_items = 0

    for cart in cart_items:

        product = (
            db.query(Product)
            .filter(Product.id == cart.product_id)
            .first()
        )

        # If product no longer exists, skip this cart item
        if not product:
            continue

        price = Decimal(str(product.price))

        item_total = (
            price * cart.quantity
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        cart_total += item_total
        total_items += cart.quantity

        # ----------------------------------------------------
        # Product image
        # ----------------------------------------------------

        image = None

        if product.images:

            if isinstance(product.images, list):

                if len(product.images) > 0:
                    image = str(product.images[0])

            elif isinstance(product.images, str):

                image = product.images

        # ----------------------------------------------------
        # Cart item
        # ----------------------------------------------------

        items.append(
            CartItemResponse(
                id=cart.id,
                product_id=product.id,
                product_name=product.name,
                price=price,
                quantity=cart.quantity,
                item_total=item_total,
                image=image,
            )
        )

    # ========================================================
    # CART TOTAL
    # ========================================================

    cart_total = cart_total.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    # ========================================================
    # TAX
    # ========================================================
    # Currently 0%.
    #
    # If you want 18% GST later:
    #
    # tax = (
    #     cart_total * Decimal("0.18")
    # ).quantize(
    #     Decimal("0.01"),
    #     rounding=ROUND_HALF_UP,
    # )

    tax = Decimal("0.00")

    tax = tax.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    # ========================================================
    # GRAND TOTAL
    # ========================================================

    grand_total = (
        cart_total + tax
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    # ========================================================
    # FINAL RESPONSE
    # ========================================================

    return CartResponse(
        items=items,
        total_items=total_items,
        cart_total=cart_total,
        tax=tax,
        grand_total=grand_total,
    )


# ============================================================
# ADD PRODUCT TO CART
# POST /cart/add
# ============================================================

@router.post(
    "/add",
    response_model=CartResponse,
)
def add_to_cart(
    cart_data: CartAddRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    # --------------------------------------------------------
    # Validate quantity
    # --------------------------------------------------------

    if cart_data.quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1",
        )

    # --------------------------------------------------------
    # Find product
    # --------------------------------------------------------

    product = (
        db.query(Product)
        .filter(Product.id == cart_data.product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    # --------------------------------------------------------
    # Check stock
    # --------------------------------------------------------

    if product.stock <= 0:
        raise HTTPException(
            status_code=400,
            detail="Product is out of stock",
        )

    # --------------------------------------------------------
    # Check existing cart item
    # --------------------------------------------------------

    existing_cart = (
        db.query(Cart)
        .filter(
            Cart.user_id == current_user.id,
            Cart.product_id == product.id,
        )
        .first()
    )

    # --------------------------------------------------------
    # Existing item
    # --------------------------------------------------------

    if existing_cart:

        new_quantity = (
            existing_cart.quantity
            + cart_data.quantity
        )

        if new_quantity > product.stock:
            raise HTTPException(
                status_code=400,
                detail=f"Only {product.stock} items available",
            )

        existing_cart.quantity = new_quantity

    # --------------------------------------------------------
    # New item
    # --------------------------------------------------------

    else:

        if cart_data.quantity > product.stock:
            raise HTTPException(
                status_code=400,
                detail=f"Only {product.stock} items available",
            )

        new_cart = Cart(
            user_id=current_user.id,
            product_id=product.id,
            quantity=cart_data.quantity,
        )

        db.add(new_cart)

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    try:

        db.commit()

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to add product to cart",
        )

    # --------------------------------------------------------
    # Return complete cart
    # --------------------------------------------------------

    return build_cart_response(
        current_user.id,
        db,
    )


# ============================================================
# UPDATE CART QUANTITY
# PUT /cart/update
# ============================================================

@router.put(
    "/update",
    response_model=CartResponse,
)
def update_cart(
    cart_data: CartUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    # --------------------------------------------------------
    # Validate quantity
    # --------------------------------------------------------

    if cart_data.quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1",
        )

    # --------------------------------------------------------
    # Find cart item
    # --------------------------------------------------------

    cart_item = (
        db.query(Cart)
        .filter(
            Cart.id == cart_data.cart_id,
            Cart.user_id == current_user.id,
        )
        .first()
    )

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found",
        )

    # --------------------------------------------------------
    # Find product
    # --------------------------------------------------------

    product = (
        db.query(Product)
        .filter(Product.id == cart_item.product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    # --------------------------------------------------------
    # Check stock
    # --------------------------------------------------------

    if cart_data.quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {product.stock} items available",
        )

    # --------------------------------------------------------
    # Update quantity
    # --------------------------------------------------------

    cart_item.quantity = cart_data.quantity

    try:

        db.commit()

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to update cart",
        )

    # --------------------------------------------------------
    # Return updated cart
    # --------------------------------------------------------

    return build_cart_response(
        current_user.id,
        db,
    )


# ============================================================
# REMOVE PRODUCT FROM CART
# DELETE /cart/remove
# ============================================================

@router.delete(
    "/remove",
    response_model=CartResponse,
)
def remove_from_cart(
    cart_data: CartRemoveRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    # --------------------------------------------------------
    # Find cart item
    # --------------------------------------------------------

    cart_item = (
        db.query(Cart)
        .filter(
            Cart.id == cart_data.cart_id,
            Cart.user_id == current_user.id,
        )
        .first()
    )

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found",
        )

    # --------------------------------------------------------
    # Delete
    # --------------------------------------------------------

    db.delete(cart_item)

    try:

        db.commit()

    except Exception:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to remove cart item",
        )

    # --------------------------------------------------------
    # Return updated cart
    # --------------------------------------------------------

    return build_cart_response(
        current_user.id,
        db,
    )


# ============================================================
# GET CART
# GET /cart
# ============================================================

@router.get(
    "",
    response_model=CartResponse,
)
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    return build_cart_response(
        current_user.id,
        db,
    )

from decimal import Decimal, ROUND_HALF_UP

from fastapi import APIRouter, Depends, HTTPException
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

from app.auth.router import get_current_user_object


# ============================================================
# ROUTER
# ============================================================

router = APIRouter(
    prefix="/cart",
    tags=["Cart"],
)


# ============================================================
# HELPER FUNCTION
# BUILD COMPLETE CART RESPONSE
# ============================================================

def build_cart_response(
    user_id: int,
    db: Session,
) -> CartResponse:

    # Get all cart items belonging to the logged-in user
    cart_items = (
        db.query(Cart)
        .filter(Cart.user_id == user_id)
        .all()
    )

    items = []

    cart_total = Decimal("0.00")
    total_items = 0

    # ========================================================
    # PROCESS EACH CART ITEM
    # ========================================================

    for cart_item in cart_items:

        # Find the product
        product = (
            db.query(Product)
            .filter(Product.id == cart_item.product_id)
            .first()
        )

        # If product was deleted, ignore this cart item
        if product is None:
            continue

        # ----------------------------------------------------
        # PRODUCT PRICE
        # ----------------------------------------------------

        try:
            price = Decimal(str(product.price))
        except Exception:
            price = Decimal("0.00")

        price = price.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        # ----------------------------------------------------
        # ITEM TOTAL
        # ----------------------------------------------------

        item_total = (
            price * cart_item.quantity
        ).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        cart_total += item_total
        total_items += cart_item.quantity

        # ----------------------------------------------------
        # PRODUCT IMAGE
        # ----------------------------------------------------

        image = None

        if product.images:

            if isinstance(product.images, list):
                if len(product.images) > 0:
                    image = str(product.images[0])

            elif isinstance(product.images, str):
                image = product.images

        # ----------------------------------------------------
        # CREATE CART ITEM RESPONSE
        # ----------------------------------------------------

        items.append(
            CartItemResponse(
                id=cart_item.id,
                product_id=product.id,
                product_name=product.name,
                price=price,
                quantity=cart_item.quantity,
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
    # Currently tax is 0%.
    #
    # To enable 18% GST later:
    #
    # tax = (
    #     cart_total * Decimal("0.18")
    # ).quantize(
    #     Decimal("0.01"),
    #     rounding=ROUND_HALF_UP,
    # )

    tax = Decimal("0.00")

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
    # RETURN CART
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
    current_user: User = Depends(get_current_user_object),
    db: Session = Depends(get_db),
):

    # --------------------------------------------------------
    # VALIDATE QUANTITY
    # --------------------------------------------------------

    if cart_data.quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1",
        )

    # --------------------------------------------------------
    # FIND PRODUCT
    # --------------------------------------------------------

    product = (
        db.query(Product)
        .filter(Product.id == cart_data.product_id)
        .first()
    )

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    # --------------------------------------------------------
    # CHECK STOCK
    # --------------------------------------------------------

    if product.stock <= 0:
        raise HTTPException(
            status_code=400,
            detail="Product is out of stock",
        )

    # --------------------------------------------------------
    # CHECK EXISTING CART ITEM
    # --------------------------------------------------------

    existing_cart = (
        db.query(Cart)
        .filter(
            Cart.user_id == current_user.id,
            Cart.product_id == product.id,
        )
        .first()
    )

    # ========================================================
    # EXISTING PRODUCT IN CART
    # ========================================================

    if existing_cart is not None:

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

    # ========================================================
    # NEW PRODUCT IN CART
    # ========================================================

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

    # ========================================================
    # SAVE
    # ========================================================

    try:

        db.commit()

    except Exception as exc:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to add product to cart",
        ) from exc

    # ========================================================
    # RETURN UPDATED CART
    # ========================================================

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
    current_user: User = Depends(get_current_user_object),
    db: Session = Depends(get_db),
):

    # --------------------------------------------------------
    # VALIDATE QUANTITY
    # --------------------------------------------------------

    if cart_data.quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1",
        )

    # --------------------------------------------------------
    # FIND CART ITEM
    # --------------------------------------------------------

    cart_item = (
        db.query(Cart)
        .filter(
            Cart.id == cart_data.cart_id,
            Cart.user_id == current_user.id,
        )
        .first()
    )

    if cart_item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found",
        )

    # --------------------------------------------------------
    # FIND PRODUCT
    # --------------------------------------------------------

    product = (
        db.query(Product)
        .filter(Product.id == cart_item.product_id)
        .first()
    )

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found",
        )

    # --------------------------------------------------------
    # CHECK STOCK
    # --------------------------------------------------------

    if product.stock <= 0:
        raise HTTPException(
            status_code=400,
            detail="Product is out of stock",
        )

    if cart_data.quantity > product.stock:
        raise HTTPException(
            status_code=400,
            detail=f"Only {product.stock} items available",
        )

    # --------------------------------------------------------
    # UPDATE QUANTITY
    # --------------------------------------------------------

    cart_item.quantity = cart_data.quantity

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    try:

        db.commit()

    except Exception as exc:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to update cart",
        ) from exc

    # --------------------------------------------------------
    # RETURN UPDATED CART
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
    current_user: User = Depends(get_current_user_object),
    db: Session = Depends(get_db),
):

    # --------------------------------------------------------
    # FIND CART ITEM
    # --------------------------------------------------------

    cart_item = (
        db.query(Cart)
        .filter(
            Cart.id == cart_data.cart_id,
            Cart.user_id == current_user.id,
        )
        .first()
    )

    if cart_item is None:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found",
        )

    # --------------------------------------------------------
    # DELETE CART ITEM
    # --------------------------------------------------------

    db.delete(cart_item)

    # --------------------------------------------------------
    # SAVE
    # --------------------------------------------------------

    try:

        db.commit()

    except Exception as exc:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to remove cart item",
        ) from exc

    # --------------------------------------------------------
    # RETURN UPDATED CART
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
    current_user: User = Depends(get_current_user_object),
    db: Session = Depends(get_db),
):

    return build_cart_response(
        current_user.id,
        db,
    )


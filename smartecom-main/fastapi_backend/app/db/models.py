from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DECIMAL,
    ForeignKey,
    DateTime,
    JSON,
    Enum,
    UniqueConstraint,
)

from sqlalchemy.orm import relationship

from app.db.database import Base


# ============================================================
# USER
# ============================================================

class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String(100),
        nullable=False,
    )

    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    password = Column(
        String(255),
        nullable=False,
    )

    role = Column(
        Enum(
            "admin",
            "staff",
            "customer",
        ),
        default="customer",
        nullable=False,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # --------------------------------------------------------
    # Cart relationship
    # --------------------------------------------------------

    cart_items = relationship(
        "Cart",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # --------------------------------------------------------
    # Order relationship
    # --------------------------------------------------------

    orders = relationship(
        "Order",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    return_requests = relationship(
        "ReturnRequest",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # --------------------------------------------------------
    # Notifications relationship
    # --------------------------------------------------------

    notifications = relationship(
        "Notification",
        back_populates="user",
        cascade="all, delete-orphan",
    )

    # --------------------------------------------------------
    # Reviews relationship
    # --------------------------------------------------------

    reviews = relationship(
        "Review",
        back_populates="user",
        cascade="all, delete-orphan",
    )

# ============================================================
# PRODUCT
# ============================================================

class Product(Base):
    __tablename__ = "products"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String(200),
        nullable=False,
    )

    description = Column(
        Text,
        nullable=True,
    )

    category = Column(
        String(100),
        nullable=False,
        index=True,
    )

    price = Column(
        DECIMAL(10, 2),
        nullable=False,
    )

    stock = Column(
        Integer,
        default=0,
        nullable=False,
    )

    popularity = Column(
        Integer,
        default=0,
        nullable=False,
    )

    average_rating = Column(
        DECIMAL(3, 2),
        default=0,
        nullable=False,
    )

    total_reviews = Column(
        Integer,
        default=0,
        nullable=False,
    )

    images = Column(
        JSON,
        nullable=True,
    )

    # --------------------------------------------------------
    # Cart relationship
    # --------------------------------------------------------

    cart_items = relationship(
        "Cart",
        back_populates="product",
        cascade="all, delete-orphan",
    )

    # --------------------------------------------------------
    # Order item relationship
    # --------------------------------------------------------

    order_items = relationship(
        "OrderItem",
        back_populates="product",
    )

    # --------------------------------------------------------
    # Reviews relationship
    # --------------------------------------------------------

    reviews = relationship(
        "Review",
        back_populates="product",
        cascade="all, delete-orphan",
    )


# ============================================================
# CART
# ============================================================

class Cart(Base):
    __tablename__ = "carts"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
        index=True,
    )

    quantity = Column(
        Integer,
        default=1,
        nullable=False,
    )

    # --------------------------------------------------------
    # User relationship
    # --------------------------------------------------------

    user = relationship(
        "User",
        back_populates="cart_items",
    )

    # --------------------------------------------------------
    # Product relationship
    # --------------------------------------------------------

    product = relationship(
        "Product",
        back_populates="cart_items",
    )

    # --------------------------------------------------------
    # Prevent duplicate product for same user
    # --------------------------------------------------------

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "product_id",
            name="unique_user_product",
        ),
    )


# ============================================================
# ORDER
# ============================================================

class Order(Base):
    __tablename__ = "orders"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    total_amount = Column(
        DECIMAL(10, 2),
        nullable=False,
    )

    order_status = Column(
        String(30),
        nullable=False,
        default="pending",
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    payment_status = Column(
        String(30),
        nullable=False,
        default="pending",
    )

    # --------------------------------------------------------
    # User relationship
    # --------------------------------------------------------

    user = relationship(
        "User",
        back_populates="orders",
    )

    # --------------------------------------------------------
    # Order items relationship
    # --------------------------------------------------------

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan",
    )

    # --------------------------------------------------------
    # Payment relationship
    # --------------------------------------------------------

    payments = relationship(
        "Payment",
        back_populates="order",
        cascade="all, delete-orphan",
    )
    return_requests = relationship(
        "ReturnRequest",
        back_populates="order",
        cascade="all, delete-orphan",
    )


# ============================================================
# ORDER ITEM
# ============================================================

class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
    )

    product_name = Column(
        String(200),
        nullable=False,
    )

    quantity = Column(
        Integer,
        nullable=False,
    )

    price = Column(
        DECIMAL(10, 2),
        nullable=False,
    )

    subtotal = Column(
        DECIMAL(10, 2),
        nullable=False,
    )

    # --------------------------------------------------------
    # Order relationship
    # --------------------------------------------------------

    order = relationship(
        "Order",
        back_populates="items",
    )

    # --------------------------------------------------------
    # Product relationship
    # --------------------------------------------------------

    product = relationship(
        "Product",
        back_populates="order_items",
    )

# ============================================================
# PAYMENT
# ============================================================

class Payment(Base):
    __tablename__ = "payments"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )

    amount = Column(
        DECIMAL(10, 2),
        nullable=False,
    )

    payment_method = Column(
        String(50),
        nullable=False,
        default="stripe",
    )

    transaction_id = Column(
        String(255),
        nullable=True,
        unique=True,
        index=True,
    )

    status = Column(
        String(30),
        nullable=False,
        default="pending",
    )

    timestamp = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    # --------------------------------------------------------
    # Order relationship
    # --------------------------------------------------------

    order = relationship(
        "Order",
        back_populates="payments",
    )
    # ============================================================
# NOTIFICATION
# ============================================================

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    type = Column(
        String(50),
        nullable=False,
    )

    message = Column(
        Text,
        nullable=False,
    )

    read_status = Column(
        String(20),
        nullable=False,
        default="unread",
    )

    timestamp = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    # --------------------------------------------------------
    # User relationship
    # --------------------------------------------------------

    user = relationship(
        "User",
        back_populates="notifications",
    )
    # ============================================================
# RETURN REQUEST
# ============================================================

class ReturnRequest(Base):
    __tablename__ = "return_requests"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    order_id = Column(
        Integer,
        ForeignKey("orders.id"),
        nullable=False,
        index=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    reason = Column(
        String(255),
        nullable=False,
    )

    comment = Column(
        Text,
        nullable=True,
    )

    status = Column(
        String(30),
        nullable=False,
        default="pending",
    )

    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    order = relationship(
        "Order",
        back_populates="return_requests",
    )

    user = relationship(
        "User",
        back_populates="return_requests",
    )

# ============================================================
# REVIEW
# ============================================================

class Review(Base):
    __tablename__ = "reviews"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
        index=True,
    )

    rating = Column(
        Integer,
        nullable=False,
    )

    comment = Column(
        Text,
        nullable=True,
    )

    status = Column(
        String(20),
        default="approved",
        nullable=False,
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
    )

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    user = relationship(
        "User",
        back_populates="reviews",
    )

    product = relationship(
        "Product",
        back_populates="reviews",
    )

    # --------------------------------------------------------
    # Constraints
    # --------------------------------------------------------

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "product_id",
            name="unique_user_product_review",
        ),
    )


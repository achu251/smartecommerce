import { useEffect, useState } from "react";
import { api } from "./api";

function Cart({ onBack, onCheckout }) {
  const [cart, setCart] = useState({
    items: [],
    total_items: 0,
    cart_total: 0,
    tax: 0,
    grand_total: 0,
  });

  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");
  const [updatingId, setUpdatingId] = useState(null);

  // ============================================================
  // LOAD CART
  // ============================================================

  const loadCart = async () => {
    try {
      const token = localStorage.getItem("access_token");

      if (!token) {
        setMessage("Please login first.");
        setLoading(false);
        return;
      }

      const data = await api.getCart(token);

      console.log("Cart API response:", data);

      setCart({
        items: Array.isArray(data.items) ? data.items : [],
        total_items: Number(data.total_items || 0),
        cart_total: Number(data.cart_total || 0),
        tax: Number(data.tax || 0),
        grand_total: Number(data.grand_total || 0),
      });

      setMessage("");
    } catch (error) {
      console.error("Load cart error:", error);
      setMessage(error.message || "Unable to load cart.");
    } finally {
      setLoading(false);
    }
  };

  // ============================================================
  // LOAD CART WHEN PAGE OPENS
  // ============================================================

  useEffect(() => {
    loadCart();
  }, []);

  // ============================================================
  // INCREASE QUANTITY
  // ============================================================

  const increaseQuantity = async (item) => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      alert("Please login first.");
      return;
    }

    try {
      setUpdatingId(item.id);

      const newQuantity = item.quantity + 1;

      const data = await api.updateCart(
        item.id,
        newQuantity,
        token
      );

      console.log("Increase response:", data);

      setCart({
        items: Array.isArray(data.items) ? data.items : [],
        total_items: Number(data.total_items || 0),
        cart_total: Number(data.cart_total || 0),
        tax: Number(data.tax || 0),
        grand_total: Number(data.grand_total || 0),
      });
    } catch (error) {
      console.error("Increase quantity error:", error);
      alert(error.message || "Unable to increase quantity.");
    } finally {
      setUpdatingId(null);
    }
  };

  // ============================================================
  // DECREASE QUANTITY
  // ============================================================

  const decreaseQuantity = async (item) => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      alert("Please login first.");
      return;
    }

    if (item.quantity <= 1) {
      return;
    }

    try {
      setUpdatingId(item.id);

      const newQuantity = item.quantity - 1;

      const data = await api.updateCart(
        item.id,
        newQuantity,
        token
      );

      console.log("Decrease response:", data);

      setCart({
        items: Array.isArray(data.items) ? data.items : [],
        total_items: Number(data.total_items || 0),
        cart_total: Number(data.cart_total || 0),
        tax: Number(data.tax || 0),
        grand_total: Number(data.grand_total || 0),
      });
    } catch (error) {
      console.error("Decrease quantity error:", error);
      alert(error.message || "Unable to decrease quantity.");
    } finally {
      setUpdatingId(null);
    }
  };

  // ============================================================
  // REMOVE ITEM
  // ============================================================

  const removeItem = async (item) => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      alert("Please login first.");
      return;
    }

    try {
      setUpdatingId(item.id);

      const data = await api.deleteCart(
        item.id,
        token
      );

      console.log("Remove response:", data);

      await loadCart();
    } catch (error) {
      console.error("Remove cart error:", error);
      alert(error.message || "Unable to remove product.");
    } finally {
      setUpdatingId(null);
    }
  };

  // ============================================================
  // LOADING
  // ============================================================

  if (loading) {
    return (
      <div className="cart-page">
        <div className="cart-loading">
          <div className="loading-spinner"></div>
          <h3>Loading your cart...</h3>
          <p>Please wait</p>
        </div>
      </div>
    );
  }

  // ============================================================
  // ERROR
  // ============================================================

  if (message) {
    return (
      <div className="cart-page">
        <div className="cart-error">
          <div className="error-icon">⚠️</div>

          <h2>Unable to load cart</h2>

          <p>{message}</p>

          <button
            className="retry-btn"
            onClick={loadCart}
          >
            Try Again
          </button>
        </div>
      </div>
    );
  }

  // ============================================================
  // EMPTY CART
  // ============================================================

  if (cart.items.length === 0) {
    return (
      <div className="cart-page">
        <div className="cart-container">

          <div className="cart-header">
            <div>
              <span className="cart-label">
                SHOPPING CART
              </span>

              <h1>
                🛒 My Cart
              </h1>

              <p>
                Your cart is currently empty
              </p>
            </div>
          </div>

          <div className="empty-cart">
            <div className="empty-cart-icon">
              🛒
            </div>

            <h2>Your cart is empty</h2>

            <p>
              Looks like you haven't added anything to
              your cart yet.
            </p>

            <button
              className="continue-shopping-btn"
              onClick={onBack}
            >
              ← Continue Shopping
            </button>
          </div>

        </div>
      </div>
    );
  }

  // ============================================================
  // CART UI
  // ============================================================

  return (
    <div className="cart-page">

      <div className="cart-container">

        {/* ================================================== */}
        {/* HEADER */}
        {/* ================================================== */}

        <div className="cart-header">

          <div>
            <span className="cart-label">
              SHOPPING CART
            </span>

            <h1>
              🛒 My Cart
            </h1>

            <p>
              {cart.total_items}{" "}
              {cart.total_items === 1
                ? "item"
                : "items"}{" "}
              in your cart
            </p>
          </div>

          <button
            className="continue-shopping-top"
            onClick={onBack}
          >
            ← Continue Shopping
          </button>

        </div>

        {/* ================================================== */}
        {/* MAIN CONTENT */}
        {/* ================================================== */}

        <div className="cart-layout">

          {/* ================================================= */}
          {/* CART ITEMS */}
          {/* ================================================= */}

          <div className="cart-items-section">

            <div className="section-title">
              <h2>Your Items</h2>

              <span>
                {cart.items.length} products
              </span>
            </div>

            {cart.items.map((item) => (

              <div
                className="cart-item-card"
                key={item.id}
              >

                {/* PRODUCT IMAGE */}

                <div className="cart-product-image">

                  {item.image ? (
                    <img
                      src={item.image}
                      alt={item.product_name}
                      onError={(e) => {
                        e.currentTarget.style.display =
                          "none";

                        e.currentTarget.parentElement
                          .querySelector(
                            ".image-placeholder"
                          )
                          ?.classList.add(
                            "show-placeholder"
                          );
                      }}
                    />
                  ) : null}

                  <div className="image-placeholder">
                    🛍️
                  </div>

                </div>

                {/* PRODUCT DETAILS */}

                <div className="cart-product-details">

                  <span className="product-small-label">
                    SMART E-COMMERCE
                  </span>

                  <h3>
                    {item.product_name}
                  </h3>

                  <p className="unit-price">
                    ₹{Number(item.price).toFixed(2)}
                    {" "}per item
                  </p>

                  {/* QUANTITY */}

                  <div className="quantity-area">

                    <span className="quantity-label">
                      Quantity
                    </span>

                    <div className="quantity-control">

                      <button
                        type="button"
                        className="quantity-btn"
                        disabled={
                          item.quantity <= 1 ||
                          updatingId === item.id
                        }
                        onClick={() =>
                          decreaseQuantity(item)
                        }
                      >
                        −
                      </button>

                      <span className="quantity-value">
                        {item.quantity}
                      </span>

                      <button
                        type="button"
                        className="quantity-btn"
                        disabled={
                          updatingId === item.id
                        }
                        onClick={() =>
                          increaseQuantity(item)
                        }
                      >
                        +
                      </button>

                    </div>

                  </div>

                </div>

                {/* ITEM TOTAL */}

                <div className="cart-item-total">

                  <span>
                    Item Total
                  </span>

                  <strong>
                    ₹
                    {Number(
                      item.item_total
                    ).toFixed(2)}
                  </strong>

                  <button
                    type="button"
                    className="remove-btn"
                    disabled={
                      updatingId === item.id
                    }
                    onClick={() =>
                      removeItem(item)
                    }
                  >
                    🗑 Remove
                  </button>

                </div>

              </div>

            ))}

          </div>

          {/* ================================================= */}
          {/* ORDER SUMMARY */}
          {/* ================================================= */}

          <aside className="cart-summary">

            <div className="summary-header">
              <h2>Order Summary</h2>
              <span>Secure checkout</span>
            </div>

            <div className="summary-row">
              <span>Items</span>

              <strong>
                {cart.total_items}
              </strong>
            </div>

            <div className="summary-row">
              <span>Subtotal</span>

              <strong>
                ₹
                {Number(
                  cart.cart_total
                ).toFixed(2)}
              </strong>
            </div>

            <div className="summary-row">
              <span>Tax</span>

              <strong>
                ₹
                {Number(
                  cart.tax
                ).toFixed(2)}
              </strong>
            </div>

            <div className="summary-row">
              <span>Delivery</span>

              <strong className="free-text">
                FREE
              </strong>
            </div>

            <div className="summary-divider"></div>

            <div className="grand-total">

              <div>
                <span>Total Amount</span>

                <small>
                  Inclusive of applicable taxes
                </small>
              </div>

              <strong>
                ₹
                {Number(
                  cart.grand_total
                ).toFixed(2)}
              </strong>

            </div>

            <button
              type="button"
              className="checkout-btn"
              disabled={loading || updatingId !== null}
              onClick={async () => {
                const token = localStorage.getItem("access_token");
                if (!token) {
                  alert("Please login first.");
                  return;
                }
                
                try {
                  const data = await api.checkout(token);
                  if (data.session_url) {
                    window.location.href = data.session_url;
                  }
                } catch (error) {
                  console.error("Checkout error:", error);
                  alert(error.message || "Failed to initiate checkout");
                }
              }}
            >
              Proceed to Checkout
              <span>→</span>
            </button>

            <div className="secure-note">
              🔒 Secure & encrypted checkout
            </div>

          </aside>

        </div>

      </div>

    </div>
  );
}

export default Cart;
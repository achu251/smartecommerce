const API_URL = "http://127.0.0.1:8000";

export const api = {
  // ============================================================
  // REGISTER
  // ============================================================

  register: async (userData) => {
    try {
      const response = await fetch(`${API_URL}/auth/register`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(userData),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Registration failed");
      }

      return data;
    } catch (error) {
      console.error("Register error:", error);

      if (error.message === "Failed to fetch") {
        throw new Error("Unable to connect to FastAPI");
      }

      throw error;
    }
  },

  // ============================================================
  // LOGIN
  // ============================================================

  login: async (loginData) => {
    try {
      const response = await fetch(`${API_URL}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(loginData),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Login failed");
      }

      return data;
    } catch (error) {
      console.error("Login error:", error);

      if (error.message === "Failed to fetch") {
        throw new Error("Unable to connect to FastAPI");
      }

      throw error;
    }
  },

  // ============================================================
  // GET CURRENT USER
  // ============================================================

  getMe: async (token) => {
    const response = await fetch(`${API_URL}/auth/me`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to get user details");
    }

    return data;
  },

  // ============================================================
  // GET PRODUCTS
  // ============================================================

  getProducts: async (token) => {
    const response = await fetch(`${API_URL}/products`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to load products");
    }

    return data;
  },

  // ============================================================
  // ADD TO CART
  // POST /cart/add
  // ============================================================

  addToCart: async (productId, quantity = 1, token) => {
    const response = await fetch(`${API_URL}/cart/add`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        product_id: Number(productId),
        quantity: Number(quantity),
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to add product to cart");
    }

    return data;
  },

  // ============================================================
  // GET CART
  // GET /cart
  // ============================================================

  getCart: async (token) => {
    const response = await fetch(`${API_URL}/cart`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to load cart");
    }

    return data;
  },

  // ============================================================
  // UPDATE CART
  // PUT /cart/update
  // ============================================================

  updateCart: async (cartId, quantity, token) => {
    const response = await fetch(`${API_URL}/cart/update`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        cart_id: Number(cartId),
        quantity: Number(quantity),
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to update cart");
    }

    return data;
  },

  // ============================================================
  // DELETE CART ITEM
  // DELETE /cart/remove
  // ============================================================

  deleteCart: async (cartId, token) => {
    const response = await fetch(`${API_URL}/cart/remove`, {
      method: "DELETE",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        cart_id: Number(cartId),
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to remove cart item");
    }

    return data;
  },

  // ============================================================
  // CREATE ORDER
  // POST /orders
  // ============================================================

  createOrder: async (paymentMethod, token) => {
    const response = await fetch(`${API_URL}/orders`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({
        payment_method: paymentMethod,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to create order");
    }

    return data;
  },

  // ============================================================
  // CHECKOUT (STRIPE)
  // POST /orders/checkout
  // ============================================================

  checkout: async (token) => {
    const response = await fetch(`${API_URL}/orders/checkout`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      }
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to initiate checkout");
    }

    return data;
  },

  // ============================================================
  // GET MY ORDERS
  // GET /orders
  // ============================================================

  getOrders: async (token) => {
    const response = await fetch(`${API_URL}/orders`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to load orders");
    }

    return data;
  },

  // ============================================================
  // GET ORDER BY ID
  // GET /orders/{orderId}
  // ============================================================

  getOrder: async (orderId, token) => {
    const response = await fetch(`${API_URL}/orders/${orderId}`, {
      method: "GET",
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to load order");
    }

    return data;
  },

  // ============================================================
  // CREATE PAYMENT ORDER
  // POST /payments/create/{orderId}
  // ============================================================

  createPaymentOrder: async (orderId, token) => {
    const response = await fetch(
      `${API_URL}/payments/create/${orderId}`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Unable to create payment order"
      );
    }

    return data;
  },

  // ============================================================
  // VERIFY PAYMENT
  // POST /payments/verify
  // ============================================================

  verifyPayment: async (paymentData, token) => {
    const response = await fetch(`${API_URL}/payments/verify`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(paymentData),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Payment verification failed"
      );
    }

    return data;
  },

  // ============================================================
  // GET PAYMENT BY ORDER
  // GET /payments/order/{orderId}
  // ============================================================

  getPayment: async (orderId, token) => {
    const response = await fetch(
      `${API_URL}/payments/order/${orderId}`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${token}`,
        },
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Unable to load payment"
      );
    }

    return data;
  },

  // ============================================================
  // REQUEST RETURN
  // POST /orders/{orderId}/return
  // ============================================================

  requestReturn: async (orderId, reason, comment, token) => {
    const response = await fetch(`${API_URL}/orders/${orderId}/return`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ reason, comment }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to request return");
    }

    return data;
  },

  // ============================================================
  // REVIEWS
  // ============================================================

  getReviews: async (productId) => {
    const response = await fetch(`${API_URL}/reviews/product/${productId}`, {
      method: "GET",
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to load reviews");
    }

    return data;
  },

  createReview: async (productId, rating, comment, token) => {
    const response = await fetch(`${API_URL}/reviews`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ product_id: productId, rating, comment }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Unable to submit review");
    }

    return data;
  },

  // ============================================================
  // RECOMMENDATIONS
  // ============================================================

  getTrendingProducts: async () => {
    const response = await fetch(`${API_URL}/products/trending`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Unable to load trending products");
    return data;
  },

  getSimilarProducts: async (productId) => {
    const response = await fetch(`${API_URL}/products/${productId}/similar`);
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Unable to load similar products");
    return data;
  },

  getRecommendations: async (userId, token) => {
    const response = await fetch(`${API_URL}/recommendations/${userId}`, {
      headers: { Authorization: `Bearer ${token}` }
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Unable to load recommendations");
    return data;
  },
};
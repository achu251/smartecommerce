import { useEffect, useState } from "react";
import { api } from "./api";
import ProductDetailsModal from "./ProductDetailsModal";
import RecommendationsWidget from "./RecommendationsWidget";

function Products() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("All");
  const [addingId, setAddingId] = useState(null);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [user, setUser] = useState(null);

  useEffect(() => {
    const loadProducts = async () => {
      try {
        const token = localStorage.getItem("access_token");

        if (!token) {
          setMessage("Please login first.");
          setLoading(false);
          return;
        }

        try {
          const userData = await api.getMe(token);
          setUser(userData);
        } catch (e) {
          console.error("Failed to fetch user", e);
        }

        const data = await api.getProducts(token);

        if (Array.isArray(data)) {
          setProducts(data);
        } else if (data?.products) {
          setProducts(data.products);
        } else {
          setMessage(data?.detail || "Unable to load products.");
        }
      } catch (error) {
        console.error("Product error:", error);
        setMessage("Unable to connect to product API.");
      } finally {
        setLoading(false);
      }
    };

    loadProducts();
  }, []);

  const addToCart = async (product) => {
    const token = localStorage.getItem("access_token");

    if (!token) {
      alert("Please login first.");
      return;
    }

    if (product.stock <= 0) {
      alert("This product is out of stock.");
      return;
    }

    try {
      setAddingId(product.id);

      const data = await api.addToCart(
        product.id,
        1,
        token
      );

      console.log("Cart response:", data);

      if (data?.detail && data.detail.toLowerCase().includes("error")) {
        alert(data.detail);
      } else {
        alert(`${product.name} added to cart! 🛒`);
      }
    } catch (error) {
      console.error("Cart error:", error);
      alert("Unable to add product to cart.");
    } finally {
      setAddingId(null);
    }
  };

  if (loading) {
    return (
      <section className="products-page">
        <div className="products-loading">
          <div className="loader"></div>
          <p>Loading products...</p>
        </div>
      </section>
    );
  }

  if (message) {
    return (
      <section className="products-page">
        <div className="products-message">
          <h3>⚠️ {message}</h3>
        </div>
      </section>
    );
  }

  const categories = [
    "All",
    ...new Set(
      products
        .map((product) => product.category)
        .filter(Boolean)
    ),
  ];

  const filteredProducts = products.filter((product) => {
    const matchesSearch =
      product.name
        ?.toLowerCase()
        .includes(search.toLowerCase()) ||
      product.description
        ?.toLowerCase()
        .includes(search.toLowerCase());

    const matchesCategory =
      category === "All" ||
      product.category === category;

    return matchesSearch && matchesCategory;
  });

  return (
    <section className="products-page">

      {/* ================= HEADER ================= */}

      <div className="products-header">

        <div>
          <span className="products-label">
            SMART E-COMMERCE
          </span>

          <h2>Our Products</h2>

          <p>
            Discover the latest products at the best prices.
          </p>
        </div>

        <div className="products-count">
          <strong>{filteredProducts.length}</strong>
          <span>Products</span>
        </div>

      </div>
      
      {user ? (
        <RecommendationsWidget 
          title="Recommended For You" 
          fetchProducts={() => api.getRecommendations(user.id, localStorage.getItem("access_token"))} 
          onProductClick={(p) => setSelectedProduct(p)} 
        />
      ) : (
        <RecommendationsWidget 
          title="Trending Products" 
          fetchProducts={() => api.getTrendingProducts()} 
          onProductClick={(p) => setSelectedProduct(p)} 
        />
      )}

      {/* ================= SEARCH + FILTER ================= */}

      <div className="product-toolbar">

        <div className="search-box">
          <span>🔍</span>

          <input
            type="text"
            placeholder="Search for products..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>

        <div className="category-filter">

          <label>Category</label>

          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
          >
            {categories.map((item) => (
              <option key={item} value={item}>
                {item}
              </option>
            ))}
          </select>

        </div>

      </div>

      {/* ================= PRODUCTS ================= */}

      {filteredProducts.length === 0 ? (

        <div className="empty-products">
          <div className="empty-icon">🛍️</div>

          <h3>No products found</h3>

          <p>
            Try searching with another product name or category.
          </p>
        </div>

      ) : (

        <div className="products-grid">

          {filteredProducts.map((product) => {

            const image =
              Array.isArray(product.images)
                ? product.images[0]
                : product.images;

            const stock = Number(product.stock || 0);

            const popularity = Number(
              product.popularity || 0
            );

            return (
              <article
                className="product-card"
                key={product.id}
              >

                {/* IMAGE */}

                <div className="product-image-container" onClick={() => setSelectedProduct(product)} style={{cursor: 'pointer'}}>

                  {product.category && (
                    <span className="category-badge">
                      {product.category}
                    </span>
                  )}

                  {stock <= 0 && (
                    <span className="out-stock-badge">
                      OUT OF STOCK
                    </span>
                  )}

                  {image ? (
                    <img
                      src={image}
                      alt={product.name}
                      className="product-image"
                    />
                  ) : (
                    <div className="no-image">
                      <span>🛍️</span>
                      <p>No Image</p>
                    </div>
                  )}

                </div>

                {/* PRODUCT DETAILS */}

                <div className="product-info">

                  <h3
                    className="product-name"
                    title={product.name}
                  >
                    {product.name}
                  </h3>

                  <p className="description">
                    {product.description ||
                      "Quality product available at the best price."}
                  </p>

                  {/* RATING */}

                  <div className="product-rating" onClick={() => setSelectedProduct(product)} style={{cursor: 'pointer'}}>

                    <span className="rating-box">
                      ⭐{" "}
                      {product.average_rating > 0
                        ? Number(product.average_rating).toFixed(1)
                        : (popularity > 0 ? popularity : "4.5")}
                    </span>

                    <span className="rating-text">
                      {product.total_reviews > 0 ? `${product.total_reviews} reviews` : "Popular choice"}
                    </span>

                  </div>

                  {/* PRICE */}

                  <div className="price-row">

                    <span className="price">
                      ₹{Number(product.price).toLocaleString("en-IN")}
                    </span>

                  </div>

                  {/* STOCK */}

                  <div className="stock-row">

                    <span
                      className={
                        stock > 0
                          ? "stock available"
                          : "stock unavailable"
                      }
                    >
                      {stock > 0
                        ? `✓ In Stock`
                        : `✕ Out of Stock`}
                    </span>

                    {stock > 0 && (
                      <span className="stock-number">
                        {stock} available
                      </span>
                    )}

                  </div>

                  {/* ADD TO CART */}

                  <button
                    className="add-cart-button"
                    disabled={
                      stock <= 0 ||
                      addingId === product.id
                    }
                    onClick={() => addToCart(product)}
                  >

                    {addingId === product.id ? (
                      <>
                        <span className="button-spinner"></span>
                        Adding...
                      </>
                    ) : stock <= 0 ? (
                      "Out of Stock"
                    ) : (
                      <>
                        🛒 Add to Cart
                      </>
                    )}

                  </button>

                </div>

              </article>
            );
          })}

        </div>

      )}

      {selectedProduct && (
        <ProductDetailsModal 
          product={selectedProduct} 
          onClose={() => setSelectedProduct(null)} 
          onProductSelect={setSelectedProduct}
        />
      )}

    </section>
  );
}

export default Products;
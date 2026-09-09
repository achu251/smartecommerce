import React, { useState, useEffect } from 'react';
import './RecommendationsWidget.css';

export default function RecommendationsWidget({ title, fetchProducts, onProductClick }) {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let isMounted = true;
    setLoading(true);
    fetchProducts()
      .then((data) => {
        if (isMounted) {
          setProducts(data);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (isMounted) {
          setError(err.message);
          setLoading(false);
        }
      });
    return () => {
      isMounted = false;
    };
  }, [fetchProducts]);

  if (loading) return <div className="recommendations-loading">Loading {title.toLowerCase()}...</div>;
  if (error || products.length === 0) return null;

  return (
    <div className="recommendations-widget">
      <h3>{title}</h3>
      <div className="recommendations-scroll">
        {products.map((product) => {
          const image = Array.isArray(product.images) ? product.images[0] : product.images;
          return (
            <div key={product.id} className="recommendation-card" onClick={() => onProductClick(product)}>
              <div className="rec-image-wrapper">
                <img src={image || 'https://via.placeholder.com/150'} alt={product.name} />
              </div>
              <div className="recommendation-info">
                <h4>{product.name}</h4>
                <p>₹{Number(product.price).toLocaleString("en-IN")}</p>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

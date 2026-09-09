import { useState, useEffect } from "react";
import { api } from "./api";
import "./ProductDetailsModal.css";
import RecommendationsWidget from "./RecommendationsWidget";

function ProductDetailsModal({ product, onClose, onProductSelect }) {
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [rating, setRating] = useState(0);
  const [hoverRating, setHoverRating] = useState(0);
  const [comment, setComment] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const loadReviews = async () => {
    try {
      const data = await api.getReviews(product.id);
      setReviews(data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReviews();
  }, [product.id]);

  const handleSubmitReview = async (e) => {
    e.preventDefault();
    if (rating === 0) {
      setError("Please select a rating.");
      return;
    }
    
    setError("");
    setSubmitting(true);
    const token = localStorage.getItem("access_token");
    
    if (!token) {
      setError("Please login to review.");
      setSubmitting(false);
      return;
    }

    try {
      await api.createReview(product.id, rating, comment, token);
      setRating(0);
      setComment("");
      // Reload reviews
      await loadReviews();
      
      // Update local product stats temporarily for UI
      product.total_reviews = (product.total_reviews || 0) + 1;
      const totalScore = reviews.reduce((acc, r) => acc + r.rating, 0) + rating;
      product.average_rating = (totalScore / product.total_reviews).toFixed(1);
      
    } catch (err) {
      setError(err.message || "Failed to submit review.");
    } finally {
      setSubmitting(false);
    }
  };

  const renderStars = (score) => {
    return "★".repeat(score) + "☆".repeat(5 - score);
  };

  const image = Array.isArray(product.images) ? product.images[0] : product.images;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Product Details</h2>
          <button className="close-button" onClick={onClose}>&times;</button>
        </div>
        
        <div className="modal-body">
          <div className="product-info-section">
            {image && <img src={image} alt={product.name} className="product-image-large" />}
            <h3 className="product-title">{product.name}</h3>
            
            <div className="star-rating-display">
              <span className="stars">{renderStars(Math.round(product.average_rating || 0))}</span>
              <span className="rating-number">{product.average_rating || 0}</span>
              <span className="review-count">({product.total_reviews || 0} reviews)</span>
            </div>
            
            <p className="product-desc">{product.description}</p>
            <div className="price-row" style={{ fontSize: '1.5rem', fontWeight: 'bold' }}>
              ₹{Number(product.price).toLocaleString("en-IN")}
            </div>
          </div>
          
          <div className="product-reviews-section">
            <h3>Customer Reviews</h3>
            
            <div className="reviews-list">
              {loading ? (
                <p>Loading reviews...</p>
              ) : reviews.length === 0 ? (
                <p style={{ color: '#888' }}>No reviews yet. Be the first to review!</p>
              ) : (
                reviews.map(review => (
                  <div key={review.id} className="review-item">
                    <div className="review-header">
                      <span className="review-stars">{renderStars(review.rating)}</span>
                      <span className="review-date">
                        {new Date(review.created_at).toLocaleDateString()}
                      </span>
                    </div>
                    {review.comment && <p className="review-comment">{review.comment}</p>}
                  </div>
                ))
              )}
            </div>
            
            <form className="review-form" onSubmit={handleSubmitReview}>
              <h4>Write a Review</h4>
              {error && <p style={{ color: 'red', fontSize: '0.9rem' }}>{error}</p>}
              
              <div className="rating-input">
                {[1, 2, 3, 4, 5].map(star => (
                  <button
                    type="button"
                    key={star}
                    className={`star-btn ${(hoverRating || rating) >= star ? 'active' : ''}`}
                    onClick={() => setRating(star)}
                    onMouseEnter={() => setHoverRating(star)}
                    onMouseLeave={() => setHoverRating(0)}
                  >
                    ★
                  </button>
                ))}
              </div>
              
              <textarea
                className="comment-input"
                placeholder="What did you think about this product?"
                value={comment}
                onChange={(e) => setComment(e.target.value)}
              />
              
              <button 
                type="submit" 
                className="submit-review-btn"
                disabled={submitting || rating === 0}
              >
                {submitting ? "Submitting..." : "Submit Review"}
              </button>
            </form>
          </div>
        </div>
        <div className="similar-products-section" style={{ padding: '0 1.5rem 1.5rem' }}>
          <RecommendationsWidget 
            title="Similar Products" 
            fetchProducts={() => api.getSimilarProducts(product.id)} 
            onProductClick={(p) => { if(onProductSelect) onProductSelect(p); }} 
          />
        </div>
      </div>
    </div>
  );
}

export default ProductDetailsModal;

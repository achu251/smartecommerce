import { useState, useEffect } from "react";
import { api } from "./api";

function Orders({ onBack }) {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [returnModal, setReturnModal] = useState({ show: false, orderId: null });
  const [returnReason, setReturnReason] = useState("");
  const [returnComment, setReturnComment] = useState("");

  const fetchOrders = async () => {
    try {
      const token = localStorage.getItem("access_token");
      if (!token) throw new Error("Not authenticated");
      const data = await api.getOrders(token);
      setOrders(data);
    } catch (err) {
      setError(err.message || "Failed to load orders");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOrders();
  }, []);

  const handleReturnRequest = async (e) => {
    e.preventDefault();
    try {
      const token = localStorage.getItem("access_token");
      await api.requestReturn(returnModal.orderId, returnReason, returnComment, token);
      alert("Return request submitted successfully");
      setReturnModal({ show: false, orderId: null });
      setReturnReason("");
      setReturnComment("");
      fetchOrders(); // refresh orders to update status
    } catch (err) {
      alert(err.message || "Failed to submit return request");
    }
  };

  if (loading) return <div className="p-4">Loading orders...</div>;
  if (error) return <div className="p-4 text-red-500">{error}</div>;

  return (
    <div className="orders-container" style={{ padding: "2rem" }}>
      <button onClick={onBack} style={{ marginBottom: "1rem" }}>
        ← Back to Dashboard
      </button>
      <h2>My Orders</h2>
      {orders.length === 0 ? (
        <p>You have no orders yet.</p>
      ) : (
        <div className="orders-list">
          {orders.map((order) => (
            <div key={order.id} style={{ border: "1px solid #ccc", padding: "1rem", marginBottom: "1rem", borderRadius: "8px" }}>
              <h3>Order #{order.id}</h3>
              <p>Status: <strong>{order.order_status}</strong></p>
              <p>Total: ${order.total_amount}</p>
              <p>Date: {new Date(order.created_at).toLocaleDateString()}</p>
              
              <div className="order-items" style={{ margin: "1rem 0" }}>
                <h4>Items:</h4>
                <ul>
                  {order.items?.map(item => (
                    <li key={item.id}>
                      {item.product_name} - Qty: {item.quantity} - ${item.subtotal}
                    </li>
                  ))}
                </ul>
              </div>

              {order.order_status.toLowerCase() === "delivered" && (
                <button 
                  onClick={() => setReturnModal({ show: true, orderId: order.id })}
                  style={{ backgroundColor: "#f44336", color: "white", border: "none", padding: "0.5rem 1rem", borderRadius: "4px", cursor: "pointer" }}
                >
                  Request Return
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {returnModal.show && (
        <div style={{ position: "fixed", top: 0, left: 0, right: 0, bottom: 0, backgroundColor: "rgba(0,0,0,0.5)", display: "flex", justifyContent: "center", alignItems: "center" }}>
          <div style={{ backgroundColor: "white", padding: "2rem", borderRadius: "8px", width: "400px" }}>
            <h3>Request Return for Order #{returnModal.orderId}</h3>
            <form onSubmit={handleReturnRequest}>
              <div style={{ marginBottom: "1rem" }}>
                <label style={{ display: "block", marginBottom: "0.5rem" }}>Reason:</label>
                <input 
                  type="text" 
                  value={returnReason}
                  onChange={(e) => setReturnReason(e.target.value)}
                  required
                  style={{ width: "100%", padding: "0.5rem" }}
                  placeholder="E.g. Defective, Wrong item"
                />
              </div>
              <div style={{ marginBottom: "1rem" }}>
                <label style={{ display: "block", marginBottom: "0.5rem" }}>Comments (Optional):</label>
                <textarea 
                  value={returnComment}
                  onChange={(e) => setReturnComment(e.target.value)}
                  style={{ width: "100%", padding: "0.5rem" }}
                />
              </div>
              <div style={{ display: "flex", justifyContent: "flex-end", gap: "1rem" }}>
                <button type="button" onClick={() => setReturnModal({ show: false, orderId: null })}>Cancel</button>
                <button type="submit" style={{ backgroundColor: "#4CAF50", color: "white", border: "none", padding: "0.5rem 1rem", borderRadius: "4px" }}>Submit Request</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

export default Orders;

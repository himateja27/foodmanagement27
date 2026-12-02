import { useEffect, useState } from 'react'
import { FiArrowRight, FiClock, FiShoppingBag } from 'react-icons/fi'
import { Link } from 'react-router-dom'
import { apiErrorMessage } from '../services/api.js'
import { getOrders } from '../services/orderService.js'

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getOrders().then((data) => setOrders(data.results || data)).catch((requestError) => setError(apiErrorMessage(requestError))).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="page-loader"><span className="spinner-border text-danger" /> Loading orders...</div>
  return <main className="page-section"><div className="container-xxl"><div className="page-heading"><div><span className="section-kicker">Order history</span><h1>My orders</h1></div><Link className="btn-brand" to="/#menu">Order again <FiArrowRight /></Link></div>{error && <div className="auth-error">{error}</div>}<div className="orders-list">{orders.map((order) => <article className="order-history-card" key={order.id}><div className="order-history-top"><div><small>#{order.order_number}</small><h2>{order.items.map((item) => item.food.name).join(', ')}</h2><p>{new Date(order.created_at).toLocaleString('en-IN')} · {order.items.length} items</p></div><span className={`order-status status-${order.status.toLowerCase()}`}>{order.status.replaceAll('_', ' ')}</span></div><div className="order-history-bottom"><span><FiClock /> Updated from the restaurant</span><strong>₹{Number(order.total_amount).toFixed(2)}</strong></div></article>)}</div>{!error && !orders.length && <div className="empty-cart"><span><FiShoppingBag /></span><h1>No orders yet</h1><p>Your confirmed orders and live status will appear here.</p><Link className="btn-brand" to="/#menu">Browse food</Link></div>}</div></main>
}

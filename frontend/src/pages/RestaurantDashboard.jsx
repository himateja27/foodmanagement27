import { useEffect, useState } from 'react'
import { FiCheck, FiClock, FiPackage, FiPower, FiX } from 'react-icons/fi'
import useAuth from '../context/useAuth.js'
import { apiErrorMessage } from '../services/api.js'
import { getOrders } from '../services/orderService.js'
import api from '../services/api.js'
import { getManagedRestaurants, getRestaurantMenu, updateMenuItem } from '../services/restaurantService.js'

export default function RestaurantDashboard() {
  const { user } = useAuth()
  const [restaurants, setRestaurants] = useState([])
  const [orders, setOrders] = useState([])
  const [menu, setMenu] = useState([])
  const [activeRestaurant, setActiveRestaurant] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    try {
      const [managed, orderData] = await Promise.all([getManagedRestaurants(), getOrders()])
      setRestaurants(managed)
      setOrders(orderData.results || orderData)
      const selected = managed[0]?.id
      setActiveRestaurant(selected ? String(selected) : '')
      if (selected) setMenu(await getRestaurantMenu(selected))
      setError('')
    } catch (requestError) { setError(apiErrorMessage(requestError)) } finally { setLoading(false) }
  }

  useEffect(() => { queueMicrotask(load) }, [])

  const chooseRestaurant = async (id) => {
    setActiveRestaurant(id)
    try { setMenu(await getRestaurantMenu(id)) } catch (requestError) { setError(apiErrorMessage(requestError)) }
  }
  const transition = async (id, status) => {
    try {
      await api.post(`/orders/${id}/transition/`, { status })
      const orderData = await getOrders()
      setOrders(orderData.results || orderData)
    } catch (requestError) { setError(apiErrorMessage(requestError)) }
  }
  const toggleFood = async (food) => {
    try {
      const updated = await updateMenuItem(activeRestaurant, food.id, { is_available: !food.is_available })
      setMenu((current) => current.map((item) => item.id === updated.id ? updated : item))
    } catch (requestError) { setError(apiErrorMessage(requestError)) }
  }

  if (loading) return <div className="page-loader"><span className="spinner-border text-danger" /> Loading kitchen...</div>
  return <main className="page-section kitchen-page"><div className="container-xxl"><div className="page-heading"><div><span className="section-kicker">{user.role.replaceAll('_', ' ')}</span><h1>Kitchen dashboard</h1></div>{restaurants.length > 1 && <select className="form-select kitchen-selector" value={activeRestaurant} onChange={(event) => chooseRestaurant(event.target.value)}>{restaurants.map((restaurant) => <option key={restaurant.id} value={restaurant.id}>{restaurant.name}</option>)}</select>}</div>{error && <div className="auth-error">{error}</div>}<div className="kitchen-summary"><article><span><FiPackage /></span><strong>{orders.length}</strong><small>Incoming & active orders</small></article><article><span><FiClock /></span><strong>{orders.filter((order) => order.status === 'PREPARING').length}</strong><small>In preparation</small></article><article><span><FiPower /></span><strong>{menu.filter((food) => food.is_available).length}</strong><small>Available dishes</small></article></div><div className="kitchen-layout"><section className="kitchen-panel"><div className="panel-title"><FiPackage /><div><h2>Order queue</h2><p>Only valid restaurant transitions are shown.</p></div></div>{orders.map((order) => <article className="kitchen-order" key={order.id}><div><strong>#{order.order_number}</strong><p>{order.items.map((item) => `${item.quantity}× ${item.food.name}`).join(', ')}</p><small>₹{order.total_amount} · {order.status.replaceAll('_', ' ')}</small></div><div className="kitchen-actions">{order.status === 'PLACED' && <><button type="button" onClick={() => transition(order.id, 'ACCEPTED')}><FiCheck /> Accept</button><button type="button" className="reject" onClick={() => transition(order.id, 'REJECTED')}><FiX /> Reject</button></>}{order.status === 'ACCEPTED' && <button type="button" onClick={() => transition(order.id, 'PREPARING')}>Start preparation</button>}{order.status === 'PREPARING' && <button type="button" onClick={() => transition(order.id, 'READY_FOR_PICKUP')}>Mark ready</button>}</div></article>)}{!orders.length && <p className="dashboard-empty">No orders for this restaurant yet.</p>}</section><section className="kitchen-panel"><div className="panel-title"><FiPower /><div><h2>Menu availability</h2><p>Toggle dishes customers can currently order.</p></div></div>{menu.map((food) => <article className="menu-toggle-row" key={food.id}><div><strong>{food.name}</strong><small>₹{food.price} · {food.category}</small></div><button type="button" className={food.is_available ? 'enabled' : ''} onClick={() => toggleFood(food)} aria-label={`${food.is_available ? 'Disable' : 'Enable'} ${food.name}`}><span /></button></article>)}</section></div></div></main>
}

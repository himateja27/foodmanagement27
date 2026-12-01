import { useEffect, useState } from 'react'
import { FiArrowLeft, FiCheck, FiClock, FiPlus, FiStar } from 'react-icons/fi'
import { Link, Navigate, useNavigate, useParams } from 'react-router-dom'
import useCart from '../context/useCart.js'
import { getFood } from '../services/foodService.js'

export default function FoodDetails() {
  const { id } = useParams()
  const navigate = useNavigate()
  const [food, setFood] = useState(null)
  const [loading, setLoading] = useState(true)
  const [missing, setMissing] = useState(false)
  const { addItem, loading: cartLoading } = useCart()

  useEffect(() => {
    let active = true
    getFood(id).then((data) => { if (active) { setFood(data); setLoading(false) } }).catch(() => { if (active) setMissing(true) })
    return () => { active = false }
  }, [id])

  const add = async () => {
    try { await addItem(food) } catch (error) { if (error.message === 'AUTH_REQUIRED') navigate('/login') }
  }

  if (missing) return <Navigate to="/" replace />
  if (loading) return <div className="page-loader"><span className="spinner-border text-danger" /> Loading food details...</div>

  return (
    <main className="page-section details-page">
      <div className="container-xxl">
        <Link className="back-link" to="/#menu"><FiArrowLeft /> Back to menu</Link>
        <div className="details-layout">
          <div className="details-image-wrap"><img src={food.image} alt={food.name} /><span className={`diet-dot ${food.type}`}><span /></span></div>
          <div className="details-content"><span className="section-kicker">{food.category}</span><div className="details-title"><h1>{food.name}</h1><span className="details-rating"><FiStar fill="currentColor" /> {food.rating}</span></div><p className="details-description">{food.description}</p><div className="details-meta"><span><FiClock /> {food.time}</span><span>Freshly prepared</span><span className={food.type}>{food.type === 'veg' ? 'Vegetarian' : 'Non-vegetarian'}</span></div><div className="ingredients"><h2>What's inside</h2><div>{food.ingredients.map((ingredient) => <span key={ingredient}><FiCheck /> {ingredient}</span>)}</div></div><div className="details-order"><div><small>Price</small><strong>₹{food.price}</strong></div><button type="button" className="btn-brand" onClick={add} disabled={cartLoading}><FiPlus /> Add to cart</button></div><p className="details-note">Prepared in a shared kitchen. Tell us about severe allergies at checkout.</p></div>
        </div>
      </div>
    </main>
  )
}

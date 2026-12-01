import { FiPlus, FiStar } from 'react-icons/fi'
import { useNavigate } from 'react-router-dom'
import useAuth from '../../context/useAuth.js'
import useCart from '../../context/useCart.js'

export default function AIRecommendationCard({ food }) {
  const { user } = useAuth()
  const { addItem, loading } = useCart()
  const navigate = useNavigate()
  const add = async () => {
    if (!user) return navigate('/login')
    try { await addItem({ id: food.id }) } catch { return }
  }
  return <article className="ai-recommendation"><img src={food.image} alt={food.name} /><div><strong>{food.name}</strong><span><FiStar fill="currentColor" /> {food.rating} · ₹{food.price}</span><button type="button" onClick={add} disabled={loading || !food.availability}><FiPlus /> Add to cart</button></div></article>
}

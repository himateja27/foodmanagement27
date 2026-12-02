import { FiClock, FiPlus, FiStar } from 'react-icons/fi'
import { Link, useNavigate } from 'react-router-dom'
import useCart from '../context/useCart.js'

export default function FoodCard({ food }) {
  const { addItem, loading } = useCart()
  const navigate = useNavigate()
  const add = async () => {
    try { await addItem(food) } catch (error) { if (error.message === 'AUTH_REQUIRED') navigate('/login') }
  }

  return (
    <article className="food-card">
      <Link className="food-image-wrap" to={`/food/${food.id}`} aria-label={`View ${food.name}`}>
        <img src={food.image} alt={food.name} className="food-image" loading="lazy" />
        <span className={`diet-dot ${food.type}`} aria-label={food.type === 'veg' ? 'Vegetarian' : 'Non-vegetarian'}><span /></span>
        <span className="food-rating"><FiStar fill="currentColor" /> {food.rating}</span>
      </Link>
      <div className="food-body">
        <div className="food-name-row">
          <h3>{food.name}</h3>
          <span className="diet-label">{food.type === 'veg' ? 'Veg' : 'Non-veg'}</span>
        </div>
        <p>{food.description}</p>
        <div className="food-meta"><span><FiClock /> {food.time}</span><span>{food.restaurant_name || 'FoodHub Kitchen'}</span></div>
        <div className="food-footer">
          <div><small>Starting at</small><strong>₹{food.price}</strong></div>
          <button type="button" className="add-button" onClick={add} disabled={loading}><FiPlus /> Add</button>
        </div>
      </div>
    </article>
  )
}

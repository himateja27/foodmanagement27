import { useEffect, useState } from 'react'
import { FiClock, FiMapPin } from 'react-icons/fi'
import { Link } from 'react-router-dom'
import { apiErrorMessage } from '../services/api.js'
import { getRestaurants } from '../services/restaurantService.js'

export default function Restaurants() {
  const [restaurants, setRestaurants] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    getRestaurants().then(setRestaurants).catch((requestError) => setError(apiErrorMessage(requestError))).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="page-loader"><span className="spinner-border text-danger" /> Finding kitchens...</div>
  return <main className="page-section"><div className="container-xxl"><div className="page-heading"><div><span className="section-kicker">Local kitchens</span><h1>Restaurants near you</h1></div></div>{error && <div className="auth-error">{error}</div>}<div className="restaurant-grid">{restaurants.map((restaurant) => <article className="restaurant-card" key={restaurant.id}><div className="restaurant-card-image">{restaurant.image ? <img src={restaurant.image} alt={restaurant.name} /> : <span>F</span>}</div><div><span className="section-kicker">{restaurant.is_active ? 'Accepting orders' : 'Closed'}</span><h2>{restaurant.name}</h2><p>{restaurant.description || 'Freshly prepared favourites from a local FoodHub kitchen.'}</p><div className="restaurant-meta"><span><FiMapPin /> {restaurant.address}</span><span><FiClock /> {restaurant.preparation_time} min</span></div><Link className="btn-brand" to={`/?restaurant=${restaurant.id}#menu`}>View menu</Link></div></article>)}</div>{!error && !restaurants.length && <div className="empty-results"><h2>No restaurants available yet</h2><p>New kitchens will appear here as they join FoodHub.</p></div>}</div></main>
}

import FoodCard from './FoodCard.jsx'
import { FiSearch } from 'react-icons/fi'

export default function FoodGrid({ foods, onClear }) {
  if (foods.length === 0) {
    return <div className="empty-results"><span><FiSearch /></span><h2>No dishes found</h2><p>Try a different search or loosen a filter or two.</p><button type="button" className="btn-brand" onClick={onClear}>Show all food</button></div>
  }

  return <div className="food-grid">{foods.map((food) => <FoodCard key={food.id} food={food} />)}</div>
}

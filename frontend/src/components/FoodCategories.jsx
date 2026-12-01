import { GiFullPizza, GiHamburger, GiNoodles, GiRiceCooker } from 'react-icons/gi'
import { LuCakeSlice, LuCupSoda, LuUtensils } from 'react-icons/lu'
import { PiBowlFood } from 'react-icons/pi'
const icons = { All: LuUtensils, Biryani: GiRiceCooker, Pizza: GiFullPizza, Burgers: GiHamburger, 'South Indian': PiBowlFood, Chinese: GiNoodles, Desserts: LuCakeSlice, Beverages: LuCupSoda }

export default function FoodCategories({ categories, selected, onSelect }) {
  return (
    <section className="category-strip" aria-label="Food categories">
      {categories.map((category) => {
        const Icon = icons[category] || LuUtensils
        return (
          <button key={category} type="button" className={`category-chip ${selected === category ? 'active' : ''}`} onClick={() => onSelect(category)}>
            <span><Icon /></span>{category}
          </button>
        )
      })}
    </section>
  )
}

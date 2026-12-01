import { FiRotateCcw, FiX } from 'react-icons/fi'
import { defaultFilters } from '../data/filters.js'

export default function FilterSidebar({ filters, setFilters, close, categories = [] }) {
  const update = (key, value) => setFilters((current) => ({ ...current, [key]: value }))

  return (
    <aside className="filter-sidebar">
      <div className="filter-heading">
        <div><span className="section-kicker">Refine your plate</span><h2>Filters</h2></div>
        {close && <button type="button" className="icon-button drawer-close" onClick={close} aria-label="Close filters"><FiX /></button>}
      </div>
      <div className="filter-group">
        <h3>Food preference</h3>
        <div className="segmented-control">
          {['all', 'veg', 'non-veg'].map((type) => <button type="button" key={type} className={filters.diet === type ? 'active' : ''} onClick={() => update('diet', type)}>{type === 'all' ? 'All' : type === 'veg' ? 'Veg' : 'Non-veg'}</button>)}
        </div>
      </div>
      <div className="filter-group">
        <div className="filter-label"><h3>Maximum price</h3><strong>₹{filters.maxPrice}</strong></div>
        <input type="range" className="form-range price-range" min="50" max="400" step="25" value={filters.maxPrice} onChange={(event) => update('maxPrice', Number(event.target.value))} aria-label="Maximum price" />
        <div className="range-labels"><span>₹50</span><span>₹400</span></div>
      </div>
      <div className="filter-group">
        <h3>Customer rating</h3>
        {[0, 4.5, 4.7].map((rating) => <label className="check-row" key={rating}><input type="radio" name="rating" checked={filters.minRating === rating} onChange={() => update('minRating', rating)} /><span className="custom-radio" /><span>{rating === 0 ? 'All ratings' : `${rating}+ stars`}</span></label>)}
      </div>
      <div className="filter-group">
        <label className="form-label" htmlFor="category">Category</label>
        <select id="category" className="form-select" value={filters.category} onChange={(event) => update('category', event.target.value)}>
          {categories.map((category) => <option key={category}>{category}</option>)}
        </select>
      </div>
      <div className="filter-group">
        <label className="form-label" htmlFor="sort">Sort by</label>
        <select id="sort" className="form-select" value={filters.sort} onChange={(event) => update('sort', event.target.value)}>
          <option value="popular">Most popular</option><option value="low">Price: Low to High</option><option value="high">Price: High to Low</option><option value="rating">Highest rated</option>
        </select>
      </div>
      <button type="button" className="clear-filter" onClick={() => setFilters(defaultFilters)}><FiRotateCcw /> Clear all filters</button>
    </aside>
  )
}

import { useDeferredValue, useEffect, useMemo, useState } from 'react'
import { FiAlertCircle, FiSearch, FiSliders } from 'react-icons/fi'
import { useSearchParams } from 'react-router-dom'
import FilterSidebar from '../components/FilterSidebar.jsx'
import FoodCategories from '../components/FoodCategories.jsx'
import FoodGrid from '../components/FoodGrid.jsx'
import HeroCarousel from '../components/HeroCarousel.jsx'
import { defaultFilters } from '../data/filters.js'
import useFoods from '../hooks/useFoods.js'
import { getFoodCategories } from '../services/foodService.js'

export default function Home() {
  const [searchParams] = useSearchParams()
  const initialDiet = searchParams.get('diet')
  const [search, setSearch] = useState(searchParams.get('search') || '')
  const [filters, setFilters] = useState({ ...defaultFilters, diet: ['veg', 'non-veg'].includes(initialDiet) ? initialDiet : 'all' })
  const [drawerOpen, setDrawerOpen] = useState(false)
  const [categoryOptions, setCategoryOptions] = useState(['All'])
  const deferredSearch = useDeferredValue(search)
  const params = useMemo(() => ({
    search: deferredSearch.trim(),
    restaurant: searchParams.get('restaurant') || '',
    type: filters.diet === 'all' ? '' : filters.diet,
    category: filters.category === 'All' ? '' : filters.category,
    max_price: filters.maxPrice,
    min_rating: filters.minRating || '',
    sort: filters.sort,
    page_size: 50
  }), [deferredSearch, filters, searchParams])

  useEffect(() => {
    getFoodCategories().then((categories) => setCategoryOptions(['All', ...categories])).catch(() => {})
  }, [])

  const { foods: visibleFoods, loading, error } = useFoods(params)

  const reset = () => { setSearch(''); setFilters(defaultFilters) }
  const chooseCategory = (category) => setFilters((current) => ({ ...current, category }))

  return (
    <main>
      <HeroCarousel />
      <div className="container-xxl discovery-section">
        <div className="discovery-heading">
          <div><span className="section-kicker">Handpicked around you</span><h2>What are you craving?</h2></div>
          <div className="trust-note"><span>4.8</span><div><strong>Customer-loved</strong><small>2,400+ verified ratings</small></div></div>
        </div>
        <FoodCategories categories={categoryOptions} selected={filters.category} onSelect={chooseCategory} />
      </div>
      <section className="menu-section" id="menu">
        <div className="container-xxl menu-layout">
          <div className="menu-content">
            <div className="menu-toolbar">
              <div><span className="section-kicker">Fresh picks for you</span><h2>{filters.category === 'All' ? 'Popular near you' : filters.category}</h2><p>{visibleFoods.length} dishes available</p></div>
              <div className="toolbar-actions">
                <label className="food-search"><FiSearch /><input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search the menu" aria-label="Search menu" /></label>
                <button type="button" className="filter-button" onClick={() => setDrawerOpen(true)}><FiSliders /> Filters</button>
              </div>
            </div>
            {error ? <div className="empty-results"><span><FiAlertCircle /></span><h2>Menu unavailable</h2><p>{error}</p><button type="button" className="btn-brand" onClick={() => window.location.reload()}>Try again</button></div> : loading ? <div className="food-loading" role="status"><span className="spinner-border text-danger" /> Loading fresh picks...</div> : <FoodGrid foods={visibleFoods} onClear={reset} />}
          </div>
          <div className="desktop-filters"><FilterSidebar filters={filters} setFilters={setFilters} categories={categoryOptions} /></div>
        </div>
      </section>
      {drawerOpen && <div className="filter-drawer-backdrop" onClick={() => setDrawerOpen(false)}><div className="filter-drawer" onClick={(event) => event.stopPropagation()}><FilterSidebar filters={filters} setFilters={setFilters} close={() => setDrawerOpen(false)} categories={categoryOptions} /></div></div>}
    </main>
  )
}

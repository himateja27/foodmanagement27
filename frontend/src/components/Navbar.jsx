import { NavLink, useLocation, useNavigate } from 'react-router-dom'
import { FiMenu, FiSearch, FiShoppingBag, FiUser } from 'react-icons/fi'
import { useState } from 'react'
import useAuth from '../context/useAuth.js'
import useCart from '../context/useCart.js'
import RealtimeNotifications from './RealtimeNotifications.jsx'

export default function Navbar() {
  const [open, setOpen] = useState(false)
  const [search, setSearch] = useState('')
  const { itemCount } = useCart()
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useAuth()

  const submitSearch = (event) => {
    event.preventDefault()
    const query = search.trim().replace(/\s+/g, ' ')
    if (!query) return
    setSearch(query)
    navigate(`/?search=${encodeURIComponent(query)}`)
    setOpen(false)
  }

  const handleLogout = () => logout().finally(() => navigate('/'))

  return (
    <header className="site-header">
      <nav className="navbar navbar-expand-lg container-xxl" aria-label="Main navigation">
        <NavLink className="brand" to="/" aria-label="FoodHub home">
          <span className="brand-mark">F</span><span>FoodHub</span>
        </NavLink>
        <button className="nav-toggler" type="button" onClick={() => setOpen((value) => !value)} aria-label="Toggle navigation" aria-expanded={open}>
          <FiMenu />
        </button>
        <div className={`nav-content ${open ? 'is-open' : ''}`}>
          <div className="primary-links">
            <NavLink end to="/">Home</NavLink>
            <NavLink to={location.pathname === '/' ? '#menu' : '/#menu'}>Food</NavLink>
            <NavLink to="/restaurants">Restaurants</NavLink>
            {user?.role === 'CUSTOMER' && <NavLink to="/orders">My Orders</NavLink>}
            {user && ['RESTAURANT_OWNER', 'RESTAURANT_STAFF'].includes(user.role) && <NavLink to="/kitchen">Kitchen</NavLink>}
            <button type="button" onClick={() => navigate('/?diet=veg')}>Veg</button>
            <button type="button" onClick={() => navigate('/?diet=non-veg')}>Non-Veg</button>
          </div>
          <div className="nav-actions">
            <form className="nav-search" onSubmit={submitSearch}>
              <FiSearch />
              <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Search a dish..." aria-label="Search food" />
            </form>
            {user ? (
              <button className="nav-user" type="button" onClick={handleLogout} title="Log out"><FiUser /> {user.full_name.split(' ')[0]}</button>
            ) : (
              <><NavLink className="login-link" to="/login">Log in</NavLink><NavLink className="signup-link" to="/signup">Sign up</NavLink></>
            )}
            <RealtimeNotifications />
            <NavLink className="cart-link" to="/cart" aria-label={`Cart with ${itemCount} items`}>
              <FiShoppingBag /><span className="cart-count">{itemCount}</span>
            </NavLink>
          </div>
        </div>
      </nav>
    </header>
  )
}

import { FiInstagram, FiMapPin, FiPhone, FiTwitter } from 'react-icons/fi'
import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="container-xxl footer-main">
        <div><Link className="brand footer-brand" to="/"><span className="brand-mark">F</span><span>FoodHub</span></Link><p>Good food from great kitchens, delivered while it is still worth eating.</p></div>
        <div><h3>Explore</h3><Link to="/">Home</Link><a href="/#menu">Browse food</a><Link to="/cart">Your cart</Link></div>
        <div><h3>Account</h3><Link to="/login">Log in</Link><Link to="/signup">Create account</Link><Link to="/checkout">Checkout</Link></div>
        <div><h3>Get in touch</h3><span><FiMapPin /> Bengaluru, India</span><a href="tel:+918045673210"><FiPhone /> +91 80 4567 3210</a><div className="social-links"><a href="https://instagram.com" aria-label="Instagram"><FiInstagram /></a><a href="https://twitter.com" aria-label="Twitter"><FiTwitter /></a></div></div>
      </div>
      <div className="container-xxl footer-bottom"><span>© 2026 FoodHub. Demo ordering experience.</span><span>Made fresh, every day.</span></div>
    </footer>
  )
}

import { useEffect, useState } from 'react'
import { FiArrowRight, FiChevronLeft, FiChevronRight, FiClock } from 'react-icons/fi'

const slides = [
  { eyebrow: 'Flat 40% off', title: 'Your cravings, delivered.', copy: 'Big flavours from neighbourhood favourites, at your door in minutes.', image: 'https://images.unsplash.com/photo-1504674900247-0877df9cc836?auto=format&fit=crop&w=1800&q=90', badge: 'Use code: FIRST40' },
  { eyebrow: 'Biryani week', title: 'A little royal. A lot delicious.', copy: 'Slow-cooked biryanis made with fragrant rice and hand-ground spices.', image: 'https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=1800&q=90', badge: 'From ₹199' },
  { eyebrow: "Today's special", title: 'Good food. Better mood.', copy: 'Freshly prepared comfort food for lunch, dinner and everything between.', image: 'https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1800&q=90', badge: 'Free delivery above ₹499' }
]

export default function HeroCarousel() {
  const [active, setActive] = useState(0)

  useEffect(() => {
    const timer = window.setInterval(() => setActive((current) => (current + 1) % slides.length), 5500)
    return () => window.clearInterval(timer)
  }, [])

  const move = (step) => setActive((current) => (current + step + slides.length) % slides.length)
  const slide = slides[active]

  return (
    <section className="hero-section" aria-label="Featured offers">
      {slides.map((item, index) => (
        <img key={item.title} className={`hero-image ${index === active ? 'is-active' : ''}`} src={item.image} alt="" aria-hidden={index !== active} />
      ))}
      <div className="hero-shade" />
      <div className="container-xxl hero-inner">
        <div className="hero-copy" key={slide.title}>
          <span className="hero-eyebrow">{slide.eyebrow}</span>
          <h1>{slide.title}</h1>
          <p>{slide.copy}</p>
          <div className="hero-actions">
            <a href="#menu" className="btn-brand">Order now <FiArrowRight /></a>
            <span className="hero-time"><FiClock /> 25-35 min</span>
          </div>
        </div>
        <div className="offer-badge">{slide.badge}</div>
      </div>
      <button className="carousel-arrow previous" type="button" onClick={() => move(-1)} aria-label="Previous offer"><FiChevronLeft /></button>
      <button className="carousel-arrow next" type="button" onClick={() => move(1)} aria-label="Next offer"><FiChevronRight /></button>
      <div className="carousel-dots">
        {slides.map((item, index) => <button key={item.title} className={index === active ? 'active' : ''} onClick={() => setActive(index)} type="button" aria-label={`Show offer ${index + 1}`} />)}
      </div>
    </section>
  )
}

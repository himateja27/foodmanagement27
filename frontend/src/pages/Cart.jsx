import { FiArrowLeft, FiMinus, FiPlus, FiShoppingBag, FiTrash2 } from 'react-icons/fi'
import { Link } from 'react-router-dom'
import useCart from '../context/useCart.js'

export default function Cart() {
  const { items, subtotal, delivery, total, updateQuantity, removeItem, clearCart } = useCart()

  if (!items.length) {
    return <main className="page-section"><div className="container-xxl empty-cart"><span><FiShoppingBag /></span><h1>Your cart is ready for something delicious</h1><p>Add a few favourites and they will be waiting here.</p><Link className="btn-brand" to="/#menu"><FiArrowLeft /> Explore food</Link></div></main>
  }

  return (
    <main className="page-section cart-page">
      <div className="container-xxl">
        <Link className="back-link" to="/#menu"><FiArrowLeft /> Continue browsing</Link>
        <div className="page-heading"><div><span className="section-kicker">Almost at your door</span><h1>Your cart</h1></div><button type="button" className="text-button danger" onClick={clearCart}><FiTrash2 /> Clear cart</button></div>
        <div className="cart-layout">
          <section className="cart-list" aria-label="Cart items">
            {items.map((item) => (
              <article className="cart-item" key={item.id}>
                <img src={item.image} alt={item.name} />
                <div className="cart-item-info"><span className={`diet-dot inline-dot ${item.type}`}><span /></span><h2>{item.name}</h2><p>{item.category} · {item.time}</p><strong>₹{item.price}</strong></div>
                <div className="quantity-control"><button type="button" onClick={() => updateQuantity(item.id, item.quantity - 1)} aria-label={`Decrease ${item.name}`}><FiMinus /></button><span>{item.quantity}</span><button type="button" onClick={() => updateQuantity(item.id, item.quantity + 1)} aria-label={`Increase ${item.name}`}><FiPlus /></button></div>
                <div className="cart-line-total"><strong>₹{item.price * item.quantity}</strong><button type="button" onClick={() => removeItem(item.id)} aria-label={`Remove ${item.name}`}><FiTrash2 /></button></div>
              </article>
            ))}
            <div className="delivery-progress"><span>{subtotal >= 499 ? 'Free delivery unlocked' : `Add ₹${499 - subtotal} more for free delivery`}</span><div><i style={{ width: `${Math.min((subtotal / 499) * 100, 100)}%` }} /></div></div>
          </section>
          <aside className="order-summary"><span className="section-kicker">Order summary</span><h2>Bill details</h2><dl><div><dt>Item subtotal</dt><dd>₹{subtotal}</dd></div><div><dt>Delivery fee</dt><dd className={delivery === 0 ? 'free' : ''}>{delivery === 0 ? 'FREE' : `₹${delivery}`}</dd></div><div><dt>Taxes & charges</dt><dd>Included</dd></div><div className="summary-total"><dt>Total</dt><dd>₹{total}</dd></div></dl><Link to="/checkout" className="btn-brand w-100">Proceed to checkout</Link><p className="secure-note">Demo checkout · No real payment is collected</p></aside>
        </div>
      </div>
    </main>
  )
}

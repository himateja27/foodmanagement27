import { useState } from 'react'
import { FiArrowLeft, FiCheckCircle, FiCreditCard, FiDollarSign, FiMapPin } from 'react-icons/fi'
import { Link, useNavigate } from 'react-router-dom'
import useAuth from '../context/useAuth.js'
import useCart from '../context/useCart.js'
import { cleanText, validateMobile } from '../data/validation.js'
import { createOrder } from '../services/orderService.js'

export default function Checkout() {
  const { items, subtotal, delivery, total, refreshCart } = useCart()
  const { user } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ name: user?.full_name || '', phone: user?.mobile || '', address: '', city: 'Bengaluru', pincode: '', payment: '' })
  const [touched, setTouched] = useState({})
  const [orderNumber, setOrderNumber] = useState('')
  const [requestError, setRequestError] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const errors = {
    name: cleanText(form.name).length >= 3 ? '' : 'Customer name must contain at least 3 characters.',
    phone: validateMobile(form.phone),
    address: cleanText(form.address).length >= 8 ? '' : 'Enter a complete delivery address.',
    city: cleanText(form.city) ? '' : 'City is required.',
    pincode: !form.pincode ? 'Pincode is required.' : /^\d{6}$/.test(form.pincode) ? '' : 'Pincode must contain exactly 6 digits.',
    payment: form.payment ? '' : 'Select a payment method.'
  }
  const isValid = items.length > 0 && Object.values(errors).every((error) => !error)

  if (orderNumber) return <main className="page-section"><div className="container-xxl order-success"><FiCheckCircle /><span className="section-kicker">Order confirmed</span><h1>That was easy.</h1><p>Your demo order <strong>#{orderNumber}</strong> was placed successfully and is being prepared. Expected arrival in 25-35 minutes.</p><button className="btn-brand" type="button" onClick={() => navigate('/')}>Back to home</button></div></main>

  if (!items.length) return <main className="page-section"><div className="container-xxl empty-cart"><h1>Your cart is empty</h1><p>Add something delicious before checking out.</p><Link className="btn-brand" to="/">Browse the menu</Link></div></main>

  const update = (event) => {
    const { name, value } = event.target
    const nextValue = ['phone', 'pincode'].includes(name) ? value.replace(/\D/g, '').slice(0, name === 'phone' ? 10 : 6) : value
    setForm((current) => ({ ...current, [name]: nextValue }))
    setTouched((current) => ({ ...current, [name]: true }))
  }

  const blur = (event) => {
    const { name } = event.target
    setTouched((current) => ({ ...current, [name]: true }))
    if (['name', 'address', 'city'].includes(name)) setForm((current) => ({ ...current, [name]: cleanText(current[name]) }))
  }

  const stateClass = (name) => touched[name] ? errors[name] ? 'invalid' : 'valid' : ''

  const submit = async (event) => {
    event.preventDefault()
    setTouched({ name: true, phone: true, address: true, city: true, pincode: true, payment: true })
    setRequestError('')
    if (!isValid || submitting) return
    setSubmitting(true)
    try {
      const order = await createOrder({
        customer_name: cleanText(form.name), mobile_number: form.phone,
        delivery_address: `${cleanText(form.address)}, ${cleanText(form.city)}`,
        pincode: form.pincode, payment_method: form.payment
      })
      setOrderNumber(order.order_number)
      await refreshCart()
      window.scrollTo({ top: 0, behavior: 'smooth' })
    } catch (error) {
      const data = error.response?.data || {}
      setRequestError(data.detail || data.cart?.[0] || Object.values(data).flat()[0] || 'Could not place your order.')
    } finally { setSubmitting(false) }
  }

  return (
    <main className="page-section checkout-page">
      <div className="container-xxl">
        <Link className="back-link" to="/cart"><FiArrowLeft /> Back to cart</Link>
        <div className="page-heading"><div><span className="section-kicker">Secure demo checkout</span><h1>Delivery & payment</h1></div></div>
        {requestError && <div className="auth-error" role="alert">{requestError}</div>}
        <form className="checkout-layout" onSubmit={submit} noValidate>
          <div className="checkout-forms">
            <section className="checkout-panel"><div className="panel-title"><FiMapPin /><div><h2>Delivery details</h2><p>Where should we bring your order?</p></div></div><div className="form-grid">
              <div><label htmlFor="name">Customer name</label><input id="name" name="name" className={stateClass('name')} value={form.name} onChange={update} onBlur={blur} placeholder="Aarav Sharma" autoComplete="name" />{touched.name && errors.name && <small className="field-error">{errors.name}</small>}</div>
              <div><label htmlFor="phone">Mobile number</label><input id="phone" name="phone" className={stateClass('phone')} value={form.phone} onChange={update} onBlur={blur} placeholder="9876543210" inputMode="numeric" autoComplete="tel" maxLength="10" />{touched.phone && errors.phone && <small className="field-error">{errors.phone}</small>}</div>
              <div className="full-field"><label htmlFor="address">Complete address</label><textarea id="address" name="address" className={stateClass('address')} value={form.address} onChange={update} onBlur={blur} placeholder="Flat, floor, street and landmark" rows="3" autoComplete="street-address" />{touched.address && errors.address && <small className="field-error">{errors.address}</small>}</div>
              <div><label htmlFor="city">City</label><input id="city" name="city" className={stateClass('city')} value={form.city} onChange={update} onBlur={blur} autoComplete="address-level2" />{touched.city && errors.city && <small className="field-error">{errors.city}</small>}</div>
              <div><label htmlFor="pincode">Pincode</label><input id="pincode" name="pincode" className={stateClass('pincode')} value={form.pincode} onChange={update} onBlur={blur} placeholder="560001" inputMode="numeric" autoComplete="postal-code" maxLength="6" />{touched.pincode && errors.pincode && <small className="field-error">{errors.pincode}</small>}</div>
            </div></section>
            <section className="checkout-panel"><div className="panel-title"><FiCreditCard /><div><h2>Payment method</h2><p>This demo never processes a real payment.</p></div></div><div className={`payment-options ${stateClass('payment')}`}><label className={form.payment === 'cash' ? 'selected' : ''}><input type="radio" name="payment" value="cash" checked={form.payment === 'cash'} onChange={update} /><FiDollarSign /><span><strong>Cash on delivery</strong><small>Pay when your food arrives</small></span></label><label className={form.payment === 'card' ? 'selected' : ''}><input type="radio" name="payment" value="card" checked={form.payment === 'card'} onChange={update} /><FiCreditCard /><span><strong>Demo card</strong><small>Simulated card payment</small></span></label></div>{touched.payment && errors.payment && <small className="field-error">{errors.payment}</small>}</section>
          </div>
          <aside className="order-summary checkout-summary"><span className="section-kicker">{items.length} items</span><h2>Your order</h2><div className="mini-order-items">{items.map((item) => <div key={item.id}><img src={item.image} alt="" /><span>{item.name}<small>{item.quantity} × ₹{item.price}</small></span><strong>₹{item.price * item.quantity}</strong></div>)}</div><dl><div><dt>Subtotal</dt><dd>₹{subtotal}</dd></div><div><dt>Delivery</dt><dd>{delivery ? `₹${delivery}` : 'FREE'}</dd></div><div className="summary-total"><dt>Total</dt><dd>₹{total}</dd></div></dl><button className="btn-brand w-100" type="submit" disabled={!isValid || submitting}>{submitting ? 'Placing order...' : 'Place demo order'}</button><p className="secure-note">No card or payment details are requested.</p></aside>
        </form>
      </div>
    </main>
  )
}

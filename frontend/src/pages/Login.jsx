import { useState } from 'react'
import { FiArrowRight, FiCheck, FiEye, FiEyeOff, FiLock, FiMail } from 'react-icons/fi'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import useAuth from '../context/useAuth.js'
import { validateEmail } from '../data/validation.js'

export default function Login() {
  const navigate = useNavigate()
  const location = useLocation()
  const { login, errorMessage } = useAuth()
  const [form, setForm] = useState({ email: '', password: '' })
  const [touched, setTouched] = useState({})
  const [showPassword, setShowPassword] = useState(false)
  const [credentialError, setCredentialError] = useState('')
  const [success, setSuccess] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const errors = { email: validateEmail(form.email), password: form.password ? '' : 'Password is required.' }
  const isValid = Object.values(errors).every((error) => !error)

  const update = (event) => {
    const { name, value } = event.target
    setForm((current) => ({ ...current, [name]: value }))
    setTouched((current) => ({ ...current, [name]: true }))
    setCredentialError('')
  }

  const blur = (event) => {
    const { name } = event.target
    setTouched((current) => ({ ...current, [name]: true }))
    if (name === 'email') setForm((current) => ({ ...current, email: current.email.trim().toLowerCase() }))
  }

  const stateClass = (name) => touched[name] ? errors[name] ? 'invalid' : 'valid' : ''

  const submit = async (event) => {
    event.preventDefault()
    setTouched({ email: true, password: true })
    if (!isValid || submitting) return
    setSubmitting(true)
    try {
      await login({ email: form.email.trim().toLowerCase(), password: form.password })
      setSuccess('Login successful. Welcome back!')
      window.setTimeout(() => navigate(location.state?.from || '/'), 700)
    } catch (requestError) {
      setCredentialError(errorMessage(requestError))
    } finally { setSubmitting(false) }
  }

  return (
    <main className="auth-page">
      <div className="auth-visual"><img src="https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=1200&q=85" alt="A welcoming restaurant table" /><div><span className="section-kicker">Welcome back</span><h1>Your next favourite meal is close.</h1><p>Sign in to keep your demo ordering experience moving.</p></div></div>
      <section className="auth-form-wrap"><div className="auth-form">
        <span className="section-kicker">Log in</span><h2>Good to see you again</h2><p>Use an account created on this device.</p>
        {credentialError && <div className="auth-error" role="alert">{credentialError}</div>}
        {success && <div className="form-success"><FiCheck /> {success}</div>}
        <form onSubmit={submit} noValidate>
          <div className="field-group"><label htmlFor="login-email">Email address</label><div className={`input-with-icon ${stateClass('email')}`}><FiMail /><input id="login-email" name="email" type="email" value={form.email} onChange={update} onBlur={blur} placeholder="you@example.com" autoComplete="email" /></div>{touched.email && errors.email && <small className="field-error">{errors.email}</small>}</div>
          <div className="field-group"><label htmlFor="login-password">Password</label><div className={`input-with-icon ${stateClass('password')}`}><FiLock /><input id="login-password" name="password" type={showPassword ? 'text' : 'password'} value={form.password} onChange={update} onBlur={blur} placeholder="Enter your password" autoComplete="current-password" /><button className="password-toggle" type="button" onClick={() => setShowPassword((value) => !value)} aria-label={showPassword ? 'Hide password' : 'Show password'}>{showPassword ? <FiEyeOff /> : <FiEye />}</button></div>{touched.password && errors.password && <small className="field-error">{errors.password}</small>}</div>
          <button type="submit" className="btn-brand w-100" disabled={!isValid || submitting || Boolean(success)}>{submitting ? 'Logging in...' : 'Log in'} <FiArrowRight /></button>
        </form>
        <p className="auth-switch">New to FoodHub? <Link to="/signup">Create an account</Link></p><p className="demo-disclaimer">JWT access tokens stay in memory. Refresh sessions use an HttpOnly cookie.</p>
      </div></section>
    </main>
  )
}

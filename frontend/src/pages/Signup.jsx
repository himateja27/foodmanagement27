import { useState } from 'react'
import { FiArrowRight, FiCheck, FiEye, FiEyeOff, FiLock, FiMail, FiPhone, FiUser, FiX } from 'react-icons/fi'
import { Link, useNavigate } from 'react-router-dom'
import useAuth from '../context/useAuth.js'
import { cleanText, passwordChecks, validateEmail, validateMobile, validateStrongPassword } from '../data/validation.js'

export default function Signup() {
  const navigate = useNavigate()
  const { register, errorMessage } = useAuth()
  const [form, setForm] = useState({ name: '', email: '', mobile: '', password: '', confirm: '' })
  const [touched, setTouched] = useState({})
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirm, setShowConfirm] = useState(false)
  const [success, setSuccess] = useState('')
  const [serverErrors, setServerErrors] = useState({})
  const [submitting, setSubmitting] = useState(false)

  const errors = {
    name: serverErrors.name || (cleanText(form.name).length < 3 ? 'Full name must contain at least 3 characters.' : ''),
    email: serverErrors.email || validateEmail(form.email),
    mobile: serverErrors.mobile || validateMobile(form.mobile),
    password: serverErrors.password || validateStrongPassword(form.password),
    confirm: serverErrors.confirm || (!form.confirm ? 'Confirm your password.' : form.confirm !== form.password ? 'Passwords do not match.' : '')
  }
  const isValid = Object.values(errors).every((error) => !error)
  const checks = passwordChecks(form.password)

  const update = (event) => {
    const { name, value } = event.target
    const nextValue = name === 'mobile' ? value.replace(/\D/g, '').slice(0, 10) : value
    setForm((current) => ({ ...current, [name]: nextValue }))
    setTouched((current) => ({ ...current, [name]: true }))
    setServerErrors((current) => ({ ...current, [name]: '', form: '' }))
  }

  const blur = (event) => {
    const { name } = event.target
    setTouched((current) => ({ ...current, [name]: true }))
    if (['name', 'email'].includes(name)) setForm((current) => ({ ...current, [name]: name === 'name' ? cleanText(current[name]) : current[name].trim().toLowerCase() }))
  }

  const stateClass = (name) => touched[name] ? errors[name] ? 'invalid' : 'valid' : ''

  const submit = async (event) => {
    event.preventDefault()
    setTouched({ name: true, email: true, mobile: true, password: true, confirm: true })
    if (!isValid || submitting) return
    setSubmitting(true)
    try {
      await register({ full_name: cleanText(form.name), email: form.email.trim().toLowerCase(), mobile: form.mobile, password: form.password, confirm_password: form.confirm })
      setSuccess('Account created successfully. Taking you to the menu...')
      window.setTimeout(() => navigate('/'), 700)
    } catch (requestError) {
      const data = requestError.response?.data || {}
      setServerErrors({
        name: data.full_name?.[0] || '', email: data.email?.[0] || '', mobile: data.mobile?.[0] || '',
        password: data.password?.[0] || data.non_field_errors?.[0] || '', confirm: data.confirm_password?.[0] || '', form: data.detail || (!Object.keys(data).length ? errorMessage(requestError) : '')
      })
    } finally { setSubmitting(false) }
  }

  const inputField = (name, label, placeholder, type, icon, suffix) => (
    <div className="field-group">
      <label htmlFor={`signup-${name}`}>{label}</label>
      <div className={`input-with-icon ${stateClass(name)}`}>
        {icon}
        <input id={`signup-${name}`} name={name} type={type} value={form[name]} onChange={update} onBlur={blur} placeholder={placeholder} autoComplete={name === 'confirm' ? 'new-password' : name === 'password' ? 'new-password' : name} maxLength={name === 'mobile' ? 10 : undefined} />
        {suffix}
      </div>
      {touched[name] && errors[name] && <small className="field-error">{errors[name]}</small>}
    </div>
  )

  return (
    <main className="auth-page signup-page">
      <div className="auth-visual"><img src="https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1200&q=85" alt="A beautifully prepared restaurant meal" /><div><span className="section-kicker">Join FoodHub</span><h1>Keep the good food coming.</h1><p>Create a browser-only demo account for a smoother ordering flow.</p></div></div>
      <section className="auth-form-wrap"><div className="auth-form">
        <span className="section-kicker">Sign up</span><h2>Create your account</h2><p>A few details and you are ready to order.</p>
        {success && <div className="form-success"><FiCheck /> {success}</div>}
        {serverErrors.form && <div className="auth-error" role="alert">{serverErrors.form}</div>}
        <form onSubmit={submit} noValidate>
          {inputField('name', 'Full name', 'Aarav Sharma', 'text', <FiUser />)}
          {inputField('email', 'Email address', 'you@example.com', 'email', <FiMail />)}
          {inputField('mobile', 'Mobile number', '9876543210', 'tel', <FiPhone />)}
          {inputField('password', 'Password', 'Create a strong password', showPassword ? 'text' : 'password', <FiLock />, <button className="password-toggle" type="button" onClick={() => setShowPassword((value) => !value)} aria-label={showPassword ? 'Hide password' : 'Show password'}>{showPassword ? <FiEyeOff /> : <FiEye />}</button>)}
          <div className={`password-rules ${touched.password ? 'touched' : ''}`} aria-live="polite">
            {[
              ['length', 'At least 8 characters'], ['uppercase', 'One uppercase letter'], ['lowercase', 'One lowercase letter'], ['number', 'One number'], ['special', 'One special character']
            ].map(([key, label]) => <span className={checks[key] ? 'met' : ''} key={key}>{checks[key] ? <FiCheck /> : <FiX />}{label}</span>)}
          </div>
          {inputField('confirm', 'Confirm password', 'Repeat your password', showConfirm ? 'text' : 'password', <FiLock />, <button className="password-toggle" type="button" onClick={() => setShowConfirm((value) => !value)} aria-label={showConfirm ? 'Hide confirm password' : 'Show confirm password'}>{showConfirm ? <FiEyeOff /> : <FiEye />}</button>)}
          <button type="submit" className="btn-brand w-100" disabled={!isValid || submitting || Boolean(success)}>{submitting ? 'Creating account...' : 'Create account'} <FiArrowRight /></button>
        </form>
        <p className="auth-switch">Already have an account? <Link to="/login">Log in</Link></p>
        <p className="demo-disclaimer">Your password is validated by Django and never stored in LocalStorage. The refresh token is held in an HttpOnly cookie.</p>
      </div></section>
    </main>
  )
}

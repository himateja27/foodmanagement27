export const cleanText = (value) => value.trim().replace(/\s+/g, ' ')

export const validateEmail = (value) => {
  const email = value.trim()
  if (!email) return 'Email address is required.'
  if (!/^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$/i.test(email)) return 'Enter a valid email address.'
  return ''
}

export const validateMobile = (value) => {
  const mobile = value.trim()
  if (!mobile) return 'Mobile number is required.'
  if (!/^\d+$/.test(mobile)) return 'Mobile number can contain digits only.'
  if (!/^\d{10}$/.test(mobile)) return 'Mobile number must contain exactly 10 digits.'
  return ''
}

export const passwordChecks = (value) => ({
  length: value.length >= 8,
  uppercase: /[A-Z]/.test(value),
  lowercase: /[a-z]/.test(value),
  number: /\d/.test(value),
  special: /[^A-Za-z0-9\s]/.test(value)
})

export const validateStrongPassword = (value) => {
  if (!value) return 'Password is required.'
  const checks = passwordChecks(value)
  if (!checks.length) return 'Password must contain at least 8 characters.'
  if (!checks.uppercase) return 'Add at least one uppercase letter.'
  if (!checks.lowercase) return 'Add at least one lowercase letter.'
  if (!checks.number) return 'Add at least one number.'
  if (!checks.special) return 'Add at least one special character.'
  return ''
}

import { useCallback, useEffect, useMemo, useState } from 'react'
import { addCartItem, clearRemoteCart, getCart, removeCartItem, updateCartItem } from '../services/cartService.js'
import CartContext from './cart.js'
import useAuth from './useAuth.js'

const emptySummary = { items: [], itemCount: 0, subtotal: '0.00', delivery: '0.00', total: '0.00' }

export function CartProvider({ children }) {
  const { user, loading: authLoading } = useAuth()
  const [summary, setSummary] = useState(emptySummary)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const applySummary = useCallback((data) => {
    setSummary({ ...data, items: data.items.map((item) => ({ ...item.food, id: item.id, foodId: item.food.id, quantity: item.quantity })) })
  }, [])

  const refreshCart = useCallback(async () => {
    if (!user) return emptySummary
    setLoading(true)
    try {
      const data = await getCart()
      applySummary(data)
      setError('')
      return data
    } catch (requestError) {
      setError(requestError.response?.data?.detail || 'Could not load your cart.')
      throw requestError
    } finally { setLoading(false) }
  }, [applySummary, user])

  useEffect(() => {
    if (!authLoading && user) queueMicrotask(() => refreshCart().catch(() => {}))
  }, [authLoading, refreshCart, user])

  const addItem = useCallback(async (food, quantity = 1) => {
    if (!user) throw new Error('AUTH_REQUIRED')
    setLoading(true)
    try {
      const data = await addCartItem(food.id, quantity)
      applySummary(data)
      setError('')
      return data
    } finally { setLoading(false) }
  }, [applySummary, user])

  const updateQuantity = useCallback(async (id, quantity) => {
    const data = quantity <= 0 ? await removeCartItem(id) : await updateCartItem(id, quantity)
    applySummary(data)
  }, [applySummary])

  const removeItem = useCallback(async (id) => applySummary(await removeCartItem(id)), [applySummary])
  const clearCart = useCallback(async () => applySummary(await clearRemoteCart()), [applySummary])
  const activeSummary = user ? summary : emptySummary

  const value = useMemo(() => ({
    items: activeSummary.items,
    itemCount: Number(activeSummary.item_count ?? activeSummary.itemCount ?? 0),
    subtotal: Number(activeSummary.subtotal), delivery: Number(activeSummary.delivery), total: Number(activeSummary.total),
    loading, error, addItem, updateQuantity, removeItem, clearCart, refreshCart
  }), [activeSummary, addItem, clearCart, error, loading, refreshCart, removeItem, updateQuantity])

  return <CartContext.Provider value={value}>{children}</CartContext.Provider>
}

import api from './api.js'

export const getCart = () => api.get('/cart/').then(({ data }) => data)
export const addCartItem = (foodId, quantity = 1) => api.post('/cart/add/', { food_id: foodId, quantity }).then(({ data }) => data)
export const updateCartItem = (itemId, quantity) => api.patch(`/cart/update/${itemId}/`, { quantity }).then(({ data }) => data)
export const removeCartItem = (itemId) => api.delete(`/cart/remove/${itemId}/`).then(({ data }) => data)
export const clearRemoteCart = () => api.delete('/cart/clear/').then(({ data }) => data)

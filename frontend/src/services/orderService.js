import api from './api.js'

export const createOrder = (payload) => api.post('/orders/create/', payload).then(({ data }) => data)
export const getOrders = () => api.get('/orders/').then(({ data }) => data)
export const getOrderStatus = (id) => api.get(`/orders/${id}/status/`).then(({ data }) => data)

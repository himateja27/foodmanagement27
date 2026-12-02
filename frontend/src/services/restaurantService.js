import api from './api.js'

export const getRestaurants = () => api.get('/restaurants/').then(({ data }) => data.results || data)
export const getManagedRestaurants = () => api.get('/restaurants/manage/').then(({ data }) => data)
export const getRestaurantMenu = (id) => api.get(`/restaurants/${id}/menu/`).then(({ data }) => data)
export const updateMenuItem = (restaurantId, foodId, payload) => api.patch(`/restaurants/${restaurantId}/menu/${foodId}/`, payload).then(({ data }) => data)

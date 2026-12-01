import api from './api.js'

export const getFoods = (params = {}) => api.get('/foods/', { params }).then(({ data }) => data)
export const getFood = (id) => api.get(`/foods/${id}/`).then(({ data }) => data)
export const getFoodCategories = () => api.get('/foods/categories/').then(({ data }) => data.categories)

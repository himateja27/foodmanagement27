import { useEffect, useState } from 'react'
import { apiErrorMessage } from '../services/api.js'
import { getFoods } from '../services/foodService.js'

export default function useFoods(params) {
  const [foods, setFoods] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getFoods(params).then((data) => {
      if (active) {
        setFoods(data.results)
        setError('')
        setLoading(false)
      }
    }).catch((requestError) => {
      if (active) {
        setError(apiErrorMessage(requestError))
        setLoading(false)
      }
    })
    return () => { active = false }
  }, [params])

  return { foods, loading, error }
}

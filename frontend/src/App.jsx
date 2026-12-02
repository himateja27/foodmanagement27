import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router-dom'
import Footer from './components/Footer.jsx'
import FoodHubAI from './components/ai/FoodHubAI.jsx'
import Navbar from './components/Navbar.jsx'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import Cart from './pages/Cart.jsx'
import Checkout from './pages/Checkout.jsx'
import FoodDetails from './pages/FoodDetails.jsx'
import Home from './pages/Home.jsx'
import Login from './pages/Login.jsx'
import Orders from './pages/Orders.jsx'
import RestaurantDashboard from './pages/RestaurantDashboard.jsx'
import Restaurants from './pages/Restaurants.jsx'
import Signup from './pages/Signup.jsx'

function HomeRoute() {
  const location = useLocation()
  return <Home key={location.search} />
}

function App() {
  return (
    <BrowserRouter>
      <Navbar />
      <Routes>
        <Route path="/" element={<HomeRoute />} />
        <Route path="/cart" element={<ProtectedRoute><Cart /></ProtectedRoute>} />
        <Route path="/checkout" element={<ProtectedRoute><Checkout /></ProtectedRoute>} />
        <Route path="/food/:id" element={<FoodDetails />} />
        <Route path="/restaurants" element={<Restaurants />} />
        <Route path="/orders" element={<ProtectedRoute><Orders /></ProtectedRoute>} />
        <Route path="/kitchen" element={<ProtectedRoute roles={['RESTAURANT_OWNER', 'RESTAURANT_STAFF']}><RestaurantDashboard /></ProtectedRoute>} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
      <Footer />
      <FoodHubAI />
    </BrowserRouter>
  )
}

export default App

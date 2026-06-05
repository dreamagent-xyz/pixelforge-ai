import { Routes, Route, Navigate, useLocation } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { getToken } from './lib/api'
import Landing from './pages/Landing.jsx'
import Login from './pages/Login.jsx'
import Setup from './pages/Setup.jsx'
import DashboardLayout from './components/DashboardLayout.jsx'
import Dashboard from './pages/Dashboard.jsx'
import Enhancer from './pages/Enhancer.jsx'
import Batch from './pages/Batch.jsx'
import History from './pages/History.jsx'
import Admin from './pages/Admin.jsx'
import Status from './pages/Status.jsx'
import Analytics from './pages/Analytics.jsx'

function RequireAuth({ children }) {
  const token = getToken()
  const loc = useLocation()
  if (!token) return <Navigate to="/login" state={{ from: loc }} replace />
  return children
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<Login />} />
      <Route path="/setup" element={<Setup />} />
      <Route path="/dashboard" element={<RequireAuth><DashboardLayout /></RequireAuth>}>
        <Route index element={<Dashboard />} />
        <Route path="enhancer" element={<Enhancer />} />
        <Route path="batch" element={<Batch />} />
        <Route path="history" element={<History />} />
        <Route path="admin" element={<Admin />} />
        <Route path="status" element={<Status />} />
        <Route path="analytics" element={<Analytics />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

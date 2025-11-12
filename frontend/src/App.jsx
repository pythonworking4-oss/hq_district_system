import React from 'react'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import Login from './pages/Login'
import HQDashboard from './pages/HQDashboard'
import HQBuilder from './pages/HQBuilder'
import DistrictSubmit from './pages/DistrictSubmit'
import AdminPanel from './pages/AdminPanel'

const router = createBrowserRouter([
  { path: '/', element: <Login /> },
  { path: '/hq', element: <HQDashboard /> },
  { path: '/hq/builder', element: <HQBuilder /> },
  { path: '/district', element: <DistrictSubmit /> },
  { path: '/admin', element: <AdminPanel /> },
])

export default function App(){
  return <RouterProvider router={router} />
}

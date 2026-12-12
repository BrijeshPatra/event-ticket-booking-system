
import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Routes, Route } from 'react-router-dom'

import ProtectedRoute from '../routes/ProtectedRoute'
import AdminRoute from '../routes/AdminRoute'
import { useAuth } from '../hooks/useAuth'

vi.mock('../hooks/useAuth', () => ({
  useAuth: vi.fn(),
}))

function renderRoutes(initialPath) {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <Routes>
        <Route path="/login" element={<h1>Login</h1>} />

        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<h1>Dashboard</h1>} />

          <Route element={<AdminRoute />}>
            <Route path="/admin" element={<h1>Admin Dashboard</h1>} />
          </Route>
        </Route>
      </Routes>
    </MemoryRouter>
  )
}

describe('Protected routes', () => {
  it('redirects unauthenticated users to login', () => {
    useAuth.mockReturnValue({
      user: null,
      loading: false,
    })

    renderRoutes('/')

    expect(
      screen.getByRole('heading', { name: 'Login' })
    ).toBeInTheDocument()
  })

  it('allows authenticated users to access dashboard', () => {
    useAuth.mockReturnValue({
      user: { id: 1, role: 'user' },
      loading: false,
    })

    renderRoutes('/')

    expect(
      screen.getByRole('heading', { name: 'Dashboard' })
    ).toBeInTheDocument()
  })

  it('prevents regular users from accessing admin pages', () => {
    useAuth.mockReturnValue({
      user: { id: 1, role: 'user' },
      loading: false,
    })

    renderRoutes('/admin')

    expect(
      screen.getByRole('heading', { name: 'Dashboard' })
    ).toBeInTheDocument()
  })

  it('allows administrators to access admin pages', () => {
    useAuth.mockReturnValue({
      user: { id: 2, role: 'admin' },
      loading: false,
    })

    renderRoutes('/admin')

    expect(
      screen.getByRole('heading', { name: 'Admin Dashboard' })
    ).toBeInTheDocument()
  })

  it('shows a loading state while restoring authentication', () => {
    useAuth.mockReturnValue({
      user: null,
      loading: true,
    })

    renderRoutes('/')

    expect(screen.getByRole('status')).toBeInTheDocument()
  })
})

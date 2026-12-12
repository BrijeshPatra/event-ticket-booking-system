import { describe, it, expect, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import App from '../App'

beforeEach(() => {
  sessionStorage.clear()
})

describe('Application routing', () => {
  it('redirects unauthenticated visitors to login', async () => {
    render(
      <MemoryRouter initialEntries={['/']}>
        <App />
      </MemoryRouter>
    )

    expect(
      await screen.findByRole('heading', {
        name: 'Welcome back',
      })
    ).toBeInTheDocument()
  })

  it('renders the registration page', () => {
    render(
      <MemoryRouter initialEntries={['/register']}>
        <App />
      </MemoryRouter>
    )

    expect(
      screen.getByRole('heading', {
        name: 'Create your account',
      })
    ).toBeInTheDocument()
  })

  it('renders a page not found for unknown routes', () => {
    render(
      <MemoryRouter initialEntries={['/unknown']}>
        <App />
      </MemoryRouter>
    )

    expect(
      screen.getByRole('heading', {
        name: 'Page not found',
      })
    ).toBeInTheDocument()
  })
})
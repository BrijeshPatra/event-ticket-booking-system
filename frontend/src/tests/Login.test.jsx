import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import Login from '../pages/Login'
import { useAuth } from '../hooks/useAuth'

vi.mock('../hooks/useAuth', () => ({
  useAuth: vi.fn(),
}))

const login = vi.fn()

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ login })
})

function renderLogin() {
  return render(
    <MemoryRouter>
      <Login />
    </MemoryRouter>
  )
}

describe('Login page', () => {
  it('renders login fields', () => {
    renderLogin()

    expect(screen.getByLabelText('Email')).toBeInTheDocument()
    expect(screen.getByLabelText('Password')).toBeInTheDocument()
  })

  it('submits login credentials', async () => {
    login.mockResolvedValue({ role: 'user' })

    const user = userEvent.setup()
    renderLogin()

    await user.type(
      screen.getByLabelText('Email'),
      'test@example.com'
    )

    await user.type(
      screen.getByLabelText('Password'),
      'Password123'
    )

    await user.click(
      screen.getByRole('button', { name: 'Sign in' })
    )

    expect(login).toHaveBeenCalledWith({
      email: 'test@example.com',
      password: 'Password123',
    })
  })

  it('displays an error when login fails', async () => {
    login.mockRejectedValue(new Error('Login failed'))

    const user = userEvent.setup()
    renderLogin()

    await user.type(
      screen.getByLabelText('Email'),
      'test@example.com'
    )

    await user.type(
      screen.getByLabelText('Password'),
      'WrongPassword'
    )

    await user.click(
      screen.getByRole('button', { name: 'Sign in' })
    )

    expect(await screen.findByRole('alert')).toBeInTheDocument()
  })
})
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import Register from '../pages/Register'
import { useAuth } from '../hooks/useAuth'

vi.mock('../hooks/useAuth', () => ({
  useAuth: vi.fn(),
}))

const register = vi.fn()

beforeEach(() => {
  vi.resetAllMocks()
  useAuth.mockReturnValue({ register })
})

function renderRegister() {
  return render(
    <MemoryRouter>
      <Register />
    </MemoryRouter>
  )
}

async function fillForm(user, confirmation = 'Password123') {
  await user.type(
    screen.getByLabelText('Full name'),
    'Test User'
  )

  await user.type(
    screen.getByLabelText('Email'),
    'test@example.com'
  )

  await user.type(
    screen.getByLabelText('Password', { exact: true }),
    'Password123'
  )

  await user.type(
    screen.getByLabelText('Confirm password'),
    confirmation
  )
}

describe('Registration page', () => {
  it('renders registration fields', () => {
    renderRegister()

    expect(screen.getByLabelText('Full name')).toBeInTheDocument()
    expect(screen.getByLabelText('Email')).toBeInTheDocument()
    expect(screen.getByLabelText('Password', {
      exact: true,
    })).toBeInTheDocument()

    expect(
      screen.getByLabelText('Confirm password')
    ).toBeInTheDocument()
  })

  it('registers a user with valid details', async () => {
    register.mockResolvedValue({ id: 1 })

    const user = userEvent.setup()
    renderRegister()

    await fillForm(user)

    await user.click(
      screen.getByRole('button', { name: 'Create account' })
    )

    expect(register).toHaveBeenCalledWith({
      name: 'Test User',
      email: 'test@example.com',
      password: 'Password123',
    })
  })

  it('rejects mismatched passwords', async () => {
    const user = userEvent.setup()
    renderRegister()

    await fillForm(user, 'DifferentPassword')

    await user.click(
      screen.getByRole('button', { name: 'Create account' })
    )

    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Passwords do not match'
    )

    expect(register).not.toHaveBeenCalled()
  })

  it('displays registration errors', async () => {
    register.mockRejectedValue(new Error('Registration failed'))

    const user = userEvent.setup()
    renderRegister()

    await fillForm(user)

    await user.click(
      screen.getByRole('button', { name: 'Create account' })
    )

    expect(await screen.findByRole('alert')).toBeInTheDocument()
  })
})

import { describe, it, expect, vi, beforeEach } from 'vitest'
import apiClient from '../api/axios'
import { login, register, getCurrentUser } from '../api/authApi'

vi.mock('../api/axios', () => ({
  default: {
    post: vi.fn(),
    get: vi.fn(),
  },
}))

beforeEach(() => {
  vi.resetAllMocks()
})

describe('Authentication API', () => {
  it('registers a new user', async () => {
    const user = {
      name: 'Test User',
      email: 'test@example.com',
      password: 'Password123',
    }

    const result = {
      id: 1,
      name: user.name,
      email: user.email,
      role: 'user',
    }

    apiClient.post.mockResolvedValue({ data: result })

    expect(await register(user)).toEqual(result)

    expect(apiClient.post).toHaveBeenCalledWith(
      '/auth/register',
      user
    )
  })

  it('logs in a user', async () => {
    const credentials = {
      email: 'test@example.com',
      password: 'Password123',
    }

    const result = {
      access_token: 'test-token',
      token_type: 'bearer',
    }

    apiClient.post.mockResolvedValue({ data: result })

    expect(await login(credentials)).toEqual(result)

    expect(apiClient.post).toHaveBeenCalledWith(
      '/auth/login',
      credentials
    )
  })

  it('retrieves the authenticated user', async () => {
    const user = {
      id: 1,
      name: 'Test User',
      role: 'user',
    }

    apiClient.get.mockResolvedValue({ data: user })

    expect(await getCurrentUser()).toEqual(user)

    expect(apiClient.get).toHaveBeenCalledWith('/auth/me')
  })

  it('propagates authentication errors', async () => {
    apiClient.post.mockRejectedValue(
      new Error('Invalid credentials')
    )

    await expect(
      login({
        email: 'test@example.com',
        password: 'wrong-password',
      })
    ).rejects.toThrow('Invalid credentials')
  })
})


import { describe, it, expect } from 'vitest'
import apiClient from '../api/axios'

describe('API client', () => {
  it('uses the configured backend API URL', () => {
    expect(apiClient.defaults.baseURL).toBe(
      import.meta.env.VITE_API_BASE_URL
    )
  })

  it('configures a request timeout', () => {
    expect(apiClient.defaults.timeout).toBe(10000)
  })

  it('uses JSON content type', () => {
    expect(
      apiClient.defaults.headers['Content-Type']
    ).toBe('application/json')
  })
})

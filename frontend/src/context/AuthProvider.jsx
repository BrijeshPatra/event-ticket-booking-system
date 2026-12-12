import { useEffect, useState } from 'react'
import { AuthContext } from './AuthContext'
import {
  login as loginApi,
  register as registerApi,
  getCurrentUser,
} from '../api/authApi'

export default function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true

    async function restoreSession() {
      const token = sessionStorage.getItem('access_token')

      try {
        if (token) {
          const currentUser = await getCurrentUser()

          if (active) {
            setUser(currentUser)
          }
        }
      } catch {
        if (active) {
          sessionStorage.removeItem('access_token')
          setUser(null)
        }
      } finally {
        if (active) {
          setLoading(false)
        }
      }
    }

    restoreSession()

    return () => {
      active = false
    }
  }, [])

  async function login(credentials) {
    const response = await loginApi(credentials)

    sessionStorage.setItem(
      'access_token',
      response.access_token
    )

    try {
      const currentUser = await getCurrentUser()
      setUser(currentUser)
      return currentUser
    } catch (error) {
      sessionStorage.removeItem('access_token')
      setUser(null)
      throw error
    }
  }

  async function register(userData) {
    return registerApi(userData)
  }

  function logout() {
    sessionStorage.removeItem('access_token')
    setUser(null)
  }

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  )
}
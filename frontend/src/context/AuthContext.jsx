import {
  createContext,
  useContext,
  useState,
  useEffect,
} from 'react'
import api from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [token, setToken] = useState(
    () => sessionStorage.getItem('access_token')
  )
  const [loading, setLoading] = useState(true)

  // Restore authentication on page refresh
  useEffect(() => {
    const savedToken = sessionStorage.getItem('access_token')

    if (!savedToken) {
      setLoading(false)
      return
    }

    api.defaults.headers.common.Authorization =
      `Bearer ${savedToken}`

    api.get('/auth/me')
      .then((response) => {
        setUser(response.data.user)
      })
      .catch(() => {
        logout()
      })
      .finally(() => {
        setLoading(false)
      })
  }, [])

  // Register
  async function register(name, email, password) {
    const response = await api.post('/auth/register', {
      name,
      email,
      password,
    })

    return response.data
  }

  // Login
  async function login(email, password) {
    const response = await api.post('/auth/login', {
      email,
      password,
    })

    const { user, access_token } = response.data

    setUser(user)
    setToken(access_token)

    sessionStorage.setItem('access_token', access_token)

    api.defaults.headers.common.Authorization =
      `Bearer ${access_token}`

    return user
  }

  // Logout
  function logout() {
    setUser(null)
    setToken(null)

    sessionStorage.removeItem('access_token')

    delete api.defaults.headers.common.Authorization
  }

  // Handle expired or invalid tokens during API requests
  useEffect(() => {
    const interceptor = api.interceptors.response.use(
      (response) => response,
      (error) => {
        if (
          error.response?.status === 401 &&
          sessionStorage.getItem('access_token')
        ) {
          logout()
        }

        return Promise.reject(error)
      }
    )

    return () => {
      api.interceptors.response.eject(interceptor)
    }
  }, [])

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        loading,
        register,
        login,
        logout,
        isAuthenticated: !!token && !!user,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
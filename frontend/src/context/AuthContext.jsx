import { createContext, useContext, useState, useEffect, useCallback } from 'react'
import { login as apiLogin, logout as apiLogout, register as apiRegister, refreshToken, getMe, clearAccessToken } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [student, setStudent] = useState(null)
  const [loading, setLoading] = useState(true)  // true while checking auth on load

  // On mount: try to restore session via refresh cookie
  useEffect(() => {
    async function restore() {
      try {
        const ok = await refreshToken()
        if (ok) {
          const me = await getMe()
          setStudent(me)
        }
      } catch { /* not logged in */ }
      finally { setLoading(false) }
    }
    restore()
  }, [])

  const login = useCallback(async (usernameOrEmail, password) => {
    const data = await apiLogin(usernameOrEmail, password)
    const me = await getMe()
    setStudent(me)
    return data
  }, [])

  const register = useCallback(async (formData) => {
    const data = await apiRegister(formData)
    const me = await getMe()
    setStudent(me)
    return data
  }, [])

  const logout = useCallback(async () => {
    await apiLogout()
    clearAccessToken()
    setStudent(null)
  }, [])

  return (
    <AuthContext.Provider value={{ student, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider')
  return ctx
}

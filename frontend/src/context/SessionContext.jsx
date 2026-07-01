import { createContext, useContext, useState, useCallback } from 'react'
import { createSession, getSessions } from '../api/client'

const SessionContext = createContext(null)

export function SessionProvider({ children }) {
  const [activeSessions, setActiveSessions] = useState({})
  const [recentSessions, setRecentSessions] = useState([])

  const startSession = useCallback(async ({ subject, topic, mode, key } = {}) => {
    const targetMode = mode || 'chat'
    const sessionKey = key || targetMode
    const session = await createSession({ subject, topic, mode: targetMode })
    setActiveSessions(prev => ({
      ...prev,
      [sessionKey]: session
    }))
    return session
  }, [])

  const loadRecentSessions = useCallback(async () => {
    try {
      const sessions = await getSessions()
      setRecentSessions(sessions)
    } catch { /* ignore */ }
  }, [])

  const clearSession = useCallback((key) => {
    if (key) {
      setActiveSessions(prev => ({
        ...prev,
        [key]: null
      }))
    } else {
      setActiveSessions({})
    }
  }, [])

  return (
    <SessionContext.Provider value={{ activeSessions, recentSessions, startSession, loadRecentSessions, clearSession }}>
      {children}
    </SessionContext.Provider>
  )
}

export function useSession() {
  return useContext(SessionContext)
}

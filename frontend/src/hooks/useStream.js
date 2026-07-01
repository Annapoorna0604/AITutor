import { useState, useRef, useCallback } from 'react'
import { streamChat } from '../api/client'

export function useStream() {
  const [streaming, setStreaming] = useState(false)
  const [error, setError] = useState(null)
  const cancelRef = useRef(null)

  const send = useCallback(({
    sessionId, message, subject, imageId, mode,
    onToken, onDone, onError,
  }) => {
    setStreaming(true)
    setError(null)

    const cancel = streamChat({
      sessionId, message, subject, imageId, mode,
      onToken,
      onDone: () => {
        setStreaming(false)
        onDone?.()
      },
      onError: (err) => {
        setStreaming(false)
        setError(err)
        onError?.(err)
      },
    })

    cancelRef.current = cancel
    return cancel
  }, [])

  const cancel = useCallback(() => {
    cancelRef.current?.()
    setStreaming(false)
  }, [])

  return { send, cancel, streaming, error }
}

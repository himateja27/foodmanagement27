import { useEffect, useRef, useState } from 'react'

export default function useWebSocket(path, { enabled = true, onMessage } = {}) {
  const [state, setState] = useState(enabled ? 'connecting' : 'idle')
  const socketRef = useRef(null)
  const callbackRef = useRef(onMessage)
  const seenRef = useRef(new Set())

  useEffect(() => { callbackRef.current = onMessage }, [onMessage])

  useEffect(() => {
    if (!enabled || !path) {
      queueMicrotask(() => setState('idle'))
      return undefined
    }
    let stopped = false
    let retry = 0
    let retryTimer

    const connect = () => {
      if (stopped) return
      const base = import.meta.env.VITE_WS_URL || `${location.protocol === 'https:' ? 'wss' : 'ws'}://${location.hostname}:8000`
      const socket = new WebSocket(`${base.replace(/\/$/, '')}${path}`)
      socketRef.current = socket
      setState('connecting')
      socket.onopen = () => { retry = 0; setState('open') }
      socket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data)
          const eventId = message.event_id
          if (eventId && seenRef.current.has(eventId)) return
          if (eventId) seenRef.current.add(eventId)
          callbackRef.current?.(message)
        } catch {
          setState('invalid-message')
        }
      }
      socket.onerror = () => setState('error')
      socket.onclose = () => {
        if (stopped) return
        setState('reconnecting')
        const delay = Math.min(1000 * 2 ** retry + Math.random() * 500, 15000)
        retry += 1
        retryTimer = window.setTimeout(connect, delay)
      }
    }

    connect()
    return () => {
      stopped = true
      window.clearTimeout(retryTimer)
      socketRef.current?.close(1000, 'Component unmounted')
      socketRef.current = null
    }
  }, [enabled, path])

  return { state, socket: socketRef }
}

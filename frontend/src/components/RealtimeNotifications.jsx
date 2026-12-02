import { useEffect, useState } from 'react'
import { FiBell, FiCheck, FiWifi } from 'react-icons/fi'
import useAuth from '../context/useAuth.js'
import useWebSocket from '../hooks/useWebSocket.js'
import { getNotifications, markNotificationRead } from '../services/realtimeService.js'

export default function RealtimeNotifications() {
  const { user } = useAuth()
  const [open, setOpen] = useState(false)
  const [items, setItems] = useState([])

  useEffect(() => {
    if (!user) return
    getNotifications().then(setItems).catch(() => {})
  }, [user])

  const { state } = useWebSocket('/ws/notifications/', {
    enabled: Boolean(user),
    onMessage: (message) => {
      if (message.event_id) {
        setItems((current) => [{ id: message.event_id, title: message.title, message: message.message, event_type: message.type, data: message.data, is_read: false, created_at: message.created_at }, ...current.filter((item) => item.id !== message.event_id)])
      }
    }
  })

  const unread = items.filter((item) => !item.is_read).length
  const markRead = async (notification) => {
    try {
      const updated = await markNotificationRead(notification.id)
      setItems((current) => current.map((item) => item.id === updated.id ? updated : item))
    } catch { /* Keep the persisted notification visible for retry. */ }
  }

  if (!user) return null
  return <div className="realtime-notifications"><button type="button" className="notification-toggle" onClick={() => setOpen((value) => !value)} aria-label={`Notifications, ${unread} unread`}><FiBell /><span>{unread}</span></button><span className={`socket-status ${state}`} title={`Realtime: ${state}`}><FiWifi /></span>{open && <div className="notification-popover"><div className="notification-popover-header"><strong>Notifications</strong><small>{state === 'open' ? 'Live' : 'Reconnecting'}</small></div><div className="notification-popover-body">{items.slice(0, 8).map((item) => <article key={item.id}><div><strong>{item.title}</strong><p>{item.message}</p></div>{!item.is_read && <button type="button" onClick={() => markRead(item)} aria-label="Mark notification read"><FiCheck /></button>}</article>)}{!items.length && <p className="notification-empty">No notifications yet.</p>}</div></div>}</div>
}

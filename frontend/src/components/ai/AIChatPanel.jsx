import { useEffect, useRef, useState } from 'react'
import useCart from '../../context/useCart.js'
import { apiErrorMessage } from '../../services/api.js'
import { getAIConversation, sendAIMessage } from '../../services/aiService.js'
import AIChatHeader from './AIChatHeader.jsx'
import AIChatInput from './AIChatInput.jsx'
import AIChatMessages from './AIChatMessages.jsx'

const suggestions = ['What should I eat today?', 'Find food under ₹200.', 'Recommend vegetarian food.', 'Show popular biryani.', 'Show my cart.', 'Where is my order?']
const initialMessages = [{ id: 'welcome', role: 'ASSISTANT', content: 'Hi, I am FoodHub AI. Ask me for dish ideas, budget picks, your cart, or order status.', recommendations: [] }]

function getSessionKey() {
  let key = sessionStorage.getItem('foodhub-ai-session')
  if (!key) {
    key = crypto.randomUUID()
    sessionStorage.setItem('foodhub-ai-session', key)
  }
  return key
}

export default function AIChatPanel({ open, onClose }) {
  const [messages, setMessages] = useState(initialMessages)
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [conversationId, setConversationId] = useState(() => Number(sessionStorage.getItem('foodhub-ai-conversation')) || null)
  const [pendingAction, setPendingAction] = useState(null)
  const loadedRef = useRef(false)
  const panelRef = useRef(null)
  const { refreshCart } = useCart()
  const sessionKey = getSessionKey()

  useEffect(() => {
    if (!open || !conversationId || loadedRef.current) return
    loadedRef.current = true
    getAIConversation(conversationId, sessionKey).then((data) => {
      setMessages(data.messages)
      setPendingAction(data.pending_action)
    }).catch(() => sessionStorage.removeItem('foodhub-ai-conversation'))
  }, [conversationId, open, sessionKey])

  useEffect(() => {
    panelRef.current?.scrollTo({ top: panelRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, loading, open])

  const send = async (text, action = {}) => {
    const trimmed = text.trim()
    if (!trimmed || loading) return
    setMessages((current) => [...current, { role: 'USER', content: trimmed }])
    setInput('')
    setError('')
    setLoading(true)
    try {
      const data = await sendAIMessage({ message: trimmed, conversation_id: conversationId || undefined, session_key: sessionKey, ...action })
      setConversationId(data.conversation_id)
      sessionStorage.setItem('foodhub-ai-conversation', String(data.conversation_id))
      setMessages((current) => [...current, { ...data.message, recommendations: data.recommendations }])
      setPendingAction(data.pending_action)
      if (action.confirm_action) refreshCart().catch(() => {})
    } catch (requestError) {
      setError(apiErrorMessage(requestError))
    } finally { setLoading(false) }
  }

  const submit = (event) => { event.preventDefault(); send(input) }

  return <aside className={`ai-chat-panel ${open ? 'open' : ''}`} aria-hidden={!open} aria-label="FoodHub AI assistant">
    <AIChatHeader onClose={onClose} />
    <div className="ai-chat-body" ref={panelRef}>
      {messages.length === 1 && <div className="ai-suggestions">{suggestions.map((question) => <button type="button" key={question} onClick={() => send(question)}>{question}</button>)}</div>}
      <AIChatMessages messages={messages} loading={loading} pendingAction={pendingAction} onConfirm={() => send('Confirm the pending cart action.', { confirm_action: true })} onCancel={() => send('Cancel the pending cart action.', { cancel_action: true })} />
      {error && <div className="ai-chat-error" role="alert">{error}</div>}
    </div>
    <AIChatInput value={input} onChange={setInput} onSubmit={submit} disabled={loading} />
    <div className="ai-chat-disclaimer">AI can make mistakes. Cart changes require confirmation.</div>
  </aside>
}

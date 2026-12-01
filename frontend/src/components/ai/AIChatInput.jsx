import { FiSend } from 'react-icons/fi'

export default function AIChatInput({ value, onChange, onSubmit, disabled }) {
  return <form className="ai-chat-input" onSubmit={onSubmit}><label className="visually-hidden" htmlFor="ai-message">Message FoodHub AI</label><input id="ai-message" value={value} onChange={(event) => onChange(event.target.value)} maxLength="1000" placeholder="Ask about food, your cart, or order..." disabled={disabled} /><button type="submit" disabled={disabled || !value.trim()} aria-label="Send message"><FiSend /></button></form>
}

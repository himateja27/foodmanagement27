import { FiX } from 'react-icons/fi'
import { RiRobot2Fill } from 'react-icons/ri'

export default function AIChatHeader({ onClose }) {
  return <header className="ai-chat-header"><div className="ai-avatar"><RiRobot2Fill /></div><div><h2>FoodHub AI</h2><span><i /> Online assistant</span></div><button type="button" onClick={onClose} aria-label="Close FoodHub AI"><FiX /></button></header>
}

import { RiRobot2Fill } from 'react-icons/ri'

export default function FloatingAIButton({ open, onClick }) {
  return <button className={`floating-ai-button ${open ? 'active' : ''}`} type="button" onClick={onClick} aria-label="Ask FoodHub AI" title="Ask FoodHub AI"><RiRobot2Fill /><span>Ask FoodHub AI</span></button>
}

import { FiCheck, FiX } from 'react-icons/fi'
import AIRecommendationCard from './AIRecommendationCard.jsx'

export default function AIChatMessages({ messages, loading, pendingAction, onConfirm, onCancel }) {
  return <div className="ai-messages" aria-live="polite">
    {messages.map((message, index) => <div className={`ai-message-row ${message.role === 'USER' ? 'from-user' : 'from-ai'}`} key={message.id || `${message.role}-${index}`}>
      <div className="ai-message-bubble">{message.content}</div>
      {message.recommendations?.length > 0 && <div className="ai-recommendations">{message.recommendations.map((food) => <AIRecommendationCard key={food.id} food={food} />)}</div>}
    </div>)}
    {pendingAction?.food && <div className="ai-confirmation"><strong>Add {pendingAction.quantity} × {pendingAction.food.name}?</strong><p>Nothing is added until you confirm.</p><div><button type="button" className="btn-brand" onClick={onConfirm}><FiCheck /> Confirm</button><button type="button" onClick={onCancel}><FiX /> Cancel</button></div></div>}
    {loading && <div className="ai-message-row from-ai"><div className="ai-typing"><span /><span /><span /></div></div>}
  </div>
}

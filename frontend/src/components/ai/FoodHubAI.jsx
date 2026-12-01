import { useState } from 'react'
import AIChatPanel from './AIChatPanel.jsx'
import FloatingAIButton from './FloatingAIButton.jsx'

export default function FoodHubAI() {
  const [open, setOpen] = useState(false)
  return <><AIChatPanel open={open} onClose={() => setOpen(false)} /><FloatingAIButton open={open} onClick={() => setOpen((value) => !value)} /></>
}

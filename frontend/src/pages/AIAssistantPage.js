import React, { useState } from 'react';
import { aiAPI } from '../utils/api';

const initialMessages = [
  {
    role: 'assistant',
    content: `Welcome to LogiTrack Americas AI Assistant!

I can help you with:
- Fleet: Vehicle status, trips, drivers, fuel, maintenance
- Financial: Revenue, expenses, invoices, P&L
- CRM: Clients, pipeline, opportunities, forecasts
- Shipments: Orders, tracking, customs, border crossings
- Compliance: Certifications, permits, USMCA

What would you like to know?`,
    suggestions: ['Fleet overview', 'Financial summary', 'Pipeline status', 'Active shipments'],
  },
];

// Fallback responses when API is unavailable
function getLocalResponse(message) {
  const msg = message.toLowerCase();

  if (msg.includes('fleet') || msg.includes('vehicle') || msg.includes('truck')) {
    return {
      content: `Fleet Overview:
- Total vehicles: 48
- In transit: 22
- Available: 18
- At border: 3
- Maintenance: 5
- Total drivers: 52 (24 on trip)

Active corridors: Monterrey-Dallas, Juarez-El Paso, GDL-San Antonio, Detroit-Toronto`,
      suggestions: ['Show vehicles in transit', 'Driver availability', 'Maintenance schedule'],
    };
  }

  if (msg.includes('financial') || msg.includes('revenue') || msg.includes('expense') || msg.includes('profit')) {
    return {
      content: `Financial Summary (This Month):
- Revenue: $385,000
- Expenses: $198,000
- Fixed Costs: $25,750/month
- Net Profit: $161,250 (41.9% margin)

Top expense categories:
  1. Fuel: $82,000 (41%)
  2. Driver pay: $45,000 (23%)
  3. Tolls: $22,000 (11%)

Outstanding invoices: $128,000
Overdue: $34,000 (3 invoices)`,
      suggestions: ['Show overdue invoices', 'Cost per mile analysis', 'Monthly trend'],
    };
  }

  if (msg.includes('pipeline') || msg.includes('deal') || msg.includes('opportunity') || msg.includes('crm') || msg.includes('client')) {
    return {
      content: `CRM & Pipeline Overview:
- Total clients: 8 (5 active, 3 prospects)
- Open opportunities: 7
- Total pipeline: $1,070,000
- Weighted value: $464,000

Hot deals (Negotiation stage):
  1. AutoParts MX - Oversize expansion: $120K (70%)
  2. ChemTech - Hazmat corridor: $200K (65%)

Quarterly forecast:
  Q1-2026: $365K pipeline, $148K weighted
  Q2-2026: $705K pipeline, $316K weighted`,
      suggestions: ['Show bow-tie analysis', 'Quarterly forecast details', 'Prospect list'],
    };
  }

  if (msg.includes('shipment') || msg.includes('cargo') || msg.includes('order')) {
    return {
      content: `Active Shipments:
- 7 total orders
- 3 in transit
- 1 at customs (ChemTech HAZMAT - El Paso)
- 2 pending pickup

Next deliveries:
  - SHP-001: AutoParts to Dallas (ETA tomorrow)
  - SHP-004: Maple Leaf to Toronto (ETA today)
  - SHP-002: ChemTech at El Paso customs

Border status: 3 active crossings, avg wait 42 min`,
      suggestions: ['Track shipment SHP-001', 'Border wait times', 'Create new shipment'],
    };
  }

  if (msg.includes('border') || msg.includes('customs') || msg.includes('crossing')) {
    return {
      content: `Border Crossing Status:
MX-US Crossings:
  - Laredo/Nuevo Laredo: 3 active, ~45 min wait
  - El Paso/Ciudad Juarez: 1 active (HAZMAT), ~62 min
  - Nogales: Clear, ~38 min avg
  - Otay Mesa/Tijuana: 1 active, ~55 min

US-CA Crossings:
  - Detroit/Windsor: 1 active, ~22 min
  - Buffalo/Fort Erie: Clear, ~18 min

FAST lane available at all major crossings for C-TPAT certified carriers.`,
      suggestions: ['Compliance status', 'FAST card holders', 'Customs declarations'],
    };
  }

  if (msg.includes('compliance') || msg.includes('permit') || msg.includes('certification')) {
    return {
      content: `Compliance Status:
- 11 active certifications
- 3 expiring within 60 days:
  * FMCSA Operating Authority (Jan 15)
  * Miguel Torres Medical Cert (Jan 10)
  * TRK-004 HAZMAT Placard (Feb 28)

Programs: C-TPAT, PIP, FAST, TWIC active
USMCA compliance: Fully certified
Compliance rate: 98%`,
      suggestions: ['Renewal calendar', 'Driver certification status', 'USMCA documentation'],
    };
  }

  return {
    content: `I can help you with:
- **Fleet**: "Show me fleet status" or "How many trucks are available?"
- **Financial**: "Monthly revenue" or "Show expenses breakdown"
- **CRM**: "Pipeline overview" or "Show prospects"
- **Shipments**: "Active shipments" or "Border crossing status"
- **Compliance**: "Expiring certifications" or "USMCA status"

Try asking me a specific question!`,
    suggestions: ['Fleet overview', 'Financial summary', 'Pipeline status', 'Active shipments'],
  };
}

export default function AIAssistantPage() {
  const [messages, setMessages] = useState(initialMessages);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSend = async (text) => {
    const message = text || input;
    if (!message.trim()) return;

    const userMsg = { role: 'user', content: message };
    setMessages(prev => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    try {
      const data = await aiAPI.chat(message);
      const assistantMsg = { role: 'assistant', content: data.response || data.content, suggestions: data.suggestions || [] };
      setMessages(prev => [...prev, assistantMsg]);
    } catch {
      // Fallback to local responses
      const response = getLocalResponse(message);
      const assistantMsg = { role: 'assistant', content: response.content, suggestions: response.suggestions };
      setMessages(prev => [...prev, assistantMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const lastSuggestions = messages.length > 0 ? messages[messages.length - 1].suggestions || [] : [];

  return (
    <div className="chat-container">
      <div className="chat-messages">
        {messages.map((msg, i) => (
          <div key={i} className={`chat-message ${msg.role}`}>
            {msg.content}
          </div>
        ))}
        {loading && (
          <div className="chat-message assistant" style={{ opacity: 0.6 }}>
            Thinking...
          </div>
        )}
      </div>

      {lastSuggestions.length > 0 && (
        <div className="chat-suggestions">
          {lastSuggestions.map((s, i) => (
            <button key={i} className="chat-suggestion" onClick={() => handleSend(s)} disabled={loading}>
              {s}
            </button>
          ))}
        </div>
      )}

      <div className="chat-input-area">
        <input
          className="form-input"
          placeholder="Ask about fleet, financial, pipeline, shipments, compliance..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={loading}
        />
        <button className="btn btn-primary" onClick={() => handleSend()} disabled={loading}>Send</button>
      </div>
    </div>
  );
}

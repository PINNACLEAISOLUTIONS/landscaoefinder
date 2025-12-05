import React, { useState, useRef, useEffect } from 'react';
import { Send, MapPin, Phone, ExternalLink, Bot, User } from 'lucide-react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs) {
  return twMerge(clsx(inputs));
}

function App() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hi! I can help you find landscaping leads. Try asking for "homeowners in Boca Raton" or "clearing jobs".' }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input;
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message: userMessage }),
      });

      const data = await response.json();

      setMessages(prev => [...prev, {
        role: 'assistant',
        content: data.response,
        leads: data.leads
      }]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'assistant', content: "Sorry, I'm having trouble connecting to the server. Make sure the backend is running." }]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-screen bg-neutral-950 text-neutral-100 max-w-4xl mx-auto shadow-2xl overflow-hidden">
      {/* Header */}
      <header className="p-4 border-b border-neutral-800 bg-neutral-950/50 backdrop-blur sticky top-0 z-10">
        <div className="flex items-center gap-2">
          <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-green-500 to-emerald-500 flex items-center justify-center shadow-lg shadow-green-500/20">
            <Bot size={24} className="text-white" />
          </div>
          <h1 className="text-2xl font-bold bg-gradient-to-r from-green-400 to-emerald-400 bg-clip-text text-transparent tracking-tight">MIAMI LOVES GREEN LANDSCAPING</h1>
        </div>
      </header>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-6">
        {messages.map((msg, idx) => (
          <div key={idx} className={cn("flex gap-4 animate-in fade-in slide-in-from-bottom-4 duration-500", msg.role === 'user' ? 'flex-row-reverse' : '')}>

            <div className={cn("w-8 h-8 rounded-full flex-shrink-0 flex items-center justify-center",
              msg.role === 'assistant' ? 'bg-gradient-to-tr from-blue-600 to-purple-600' : 'bg-neutral-700')}>
              {msg.role === 'assistant' ? <Bot size={16} /> : <User size={16} />}
            </div>

            <div className={cn("max-w-[80%] space-y-2", msg.role === 'user' ? 'items-end' : '')}>
              <div className={cn("p-4 rounded-2xl leading-relaxed text-sm md:text-base",
                msg.role === 'user' ? 'bg-neutral-800 text-white rounded-tr-sm' : 'bg-transparent text-neutral-200 pl-0')}>
                {msg.content}
              </div>

              {/* Render Leads Cards if available */}
              {msg.leads && (
                <div className="grid grid-cols-1 gap-3 mt-4">
                  {msg.leads.map((lead, i) => (
                    <div key={i} className="bg-neutral-900 border border-neutral-800 p-4 rounded-xl hover:border-neutral-600 transition-colors group">
                      <div className="flex justify-between items-start">
                        <h3 className="font-semibold text-blue-300 pr-4">{lead.Title}</h3>
                        <span className="text-xs font-mono bg-neutral-800 px-2 py-1 rounded text-neutral-400">{lead.Source}</span>
                      </div>

                      <div className="flex items-center gap-2 text-neutral-400 text-sm mt-2">
                        <MapPin size={14} />
                        <span>{lead.Location}</span>
                      </div>

                      {lead.Link && (
                        <a href={lead.Link} target="_blank" rel="noopener noreferrer"
                          className="inline-flex items-center gap-2 mt-3 text-sm text-purple-400 hover:text-purple-300 font-medium">
                          View details <ExternalLink size={14} />
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="flex gap-4">
            <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-blue-600 to-purple-600 flex-shrink-0 flex items-center justify-center animate-pulse">
              <Bot size={16} />
            </div>
            <div className="p-4 pl-0 text-neutral-400 text-sm animate-pulse">Thinking...</div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="p-4 bg-neutral-950 border-t border-neutral-800">
        <form onSubmit={handleSubmit} className="relative max-w-2xl mx-auto">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about leads in Hollywood..."
            className="w-full bg-neutral-900 border-none rounded-full py-4 pl-6 pr-14 text-neutral-100 placeholder-neutral-500 focus:ring-2 focus:ring-blue-500/50 shadow-inner"
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="absolute right-2 top-2 p-2 bg-neutral-800 hover:bg-neutral-700 rounded-full text-white transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send size={20} />
          </button>
        </form>
        <p className="text-center text-neutral-600 text-xs mt-3">
          Landscaping AI may display inaccurate info, please verify leads independently.
        </p>
      </div>
    </div>
  );
}

export default App;

import React, { useRef, useState } from 'react';
import { Bot, Send, ShoppingBag } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { FoodImage } from '../../components/common/FoodImage';
import { useCart } from '../../context/CartContext';
import { useSession } from '../../context/SessionContext';
import { chatApi } from '../../services/chatApi';
import { userApi } from '../../services/userApi';
import type { Booking, MenuItem, Order } from '../../types';

interface Message {
  id: number;
  sender: 'USER' | 'BOT' | 'ERROR';
  text: string;
  menuItems?: MenuItem[];
  orders?: Order[];
  events?: Booking[];
  quickReplies?: string[];
}

const INITIAL_MESSAGES: Message[] = [
  {
    id: 1,
    sender: 'BOT',
    text: 'Hi! I am your Floating Flavors AI assistant. Ask me for menu recommendations, order status, or say "add paneer bowl to cart".',
    quickReplies: ['Show popular dishes', 'Track my last order', 'Add paneer bowl'],
  },
];

export const ChatBotPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();
  const { addToCart, refreshCart } = useCart();

  const [messages, setMessages] = useState<Message[]>(INITIAL_MESSAGES);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const listRef = useRef<HTMLDivElement | null>(null);

  const sendMessage = async (text: string) => {
    const trimmed = text.trim();
    if (!trimmed || loading) return;

    const userMsg: Message = { id: Date.now(), sender: 'USER', text: trimmed };
    setMessages((prev) => [...prev, userMsg]);
    setInput('');
    setLoading(true);

    // Scroll down only when the user sends a message (not when AI responds)
    window.requestAnimationFrame(() => {
      listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' });
    });

    try {
      const res = await chatApi.sendMessage(user?.id ?? 0, trimmed);

      const cartItemId = Math.trunc(res.cart_item?.id ?? 0);
      if (res.type === 'add_to_cart' && cartItemId > 0 && user?.id) {
        const qty = Math.min(10, Math.max(1, res.cart_item?.quantity ?? 1));
        const price = Math.trunc(res.cart_item?.price ?? 0);
        for (let i = 0; i < qty; i++) {
          await userApi.addToCart(user.id, cartItemId, price).catch(() => {});
        }
        await refreshCart();
      }

      const botMsg: Message = {
        id: Date.now() + 1,
        sender: 'BOT',
        text: res.reply || res.message || 'Here is what I found:',
        menuItems: res.menu_items ?? undefined,
        orders: res.orders ?? undefined,
        events: res.events ?? res.corporate_bookings ?? undefined,
        quickReplies: res.quick_replies ?? undefined,
      };
      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      const msg = err instanceof Error ? err.message : 'Unable to reach AI Chatbot server on port 8000.';
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now() + 1,
          sender: 'ERROR',
          text: `AI Chatbot error: ${msg}. Make sure the FastAPI RAG server is running on port 8000.`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto h-[calc(100vh-11rem)] md:h-[calc(100vh-8rem)] bg-surface-card rounded-3xl border border-gray-200 flex flex-col overflow-hidden">
      <div className="p-4 border-b border-gray-100 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-2xl bg-teal-50 text-accent-teal flex items-center justify-center">
            <Bot className="w-5 h-5" />
          </div>
          <div>
            <h1 className="text-base font-bold text-ink-primary">Floating Flavors AI</h1>
            <p className="text-xs text-admin-green-dark font-medium">
              {loading ? 'Thinking...' : 'RAG Assistant • Port 8000'}
            </p>
          </div>
        </div>
        <button type="button" onClick={() => navigate('/user/menu')} className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold cursor-pointer">
          <ShoppingBag className="w-3.5 h-3.5 text-brand-orange" />
          <span>Open Menu</span>
        </button>
      </div>

      <div ref={listRef} className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50/50">
        {messages.map((msg) => (
          <div key={msg.id} className={`flex flex-col ${msg.sender === 'USER' ? 'items-end' : 'items-start'}`}>
            <div
              className={`max-w-[85%] rounded-2xl px-4 py-2.5 text-sm ${
                msg.sender === 'USER'
                  ? 'bg-brand-orange text-white rounded-br-xs'
                  : msg.sender === 'ERROR'
                  ? 'bg-red-50 border border-red-200 text-red-700 rounded-bl-xs'
                  : 'bg-white border border-gray-200 text-ink-primary rounded-bl-xs'
              }`}
            >
              {msg.text}
            </div>

            {msg.menuItems && msg.menuItems.length > 0 && (
              <div className="mt-2 grid sm:grid-cols-2 gap-2.5 max-w-lg w-full">
                {msg.menuItems.map((item) => (
                  <div key={item.id} className="bg-white rounded-2xl border border-gray-200 p-3 flex items-center justify-between gap-2">
                    <div className="flex items-center gap-2.5 min-w-0">
                      <div className="w-9 h-9 rounded-xl bg-orange-50 text-brand-orange flex items-center justify-center shrink-0 overflow-hidden">
                        <FoodImage src={item.image_full ?? item.image_url} alt={item.name} iconClassName="w-4 h-4" />
                      </div>
                      <div className="min-w-0">
                        <p className="text-xs font-bold truncate">{item.name}</p>
                        <p className="text-xs text-brand-orange font-semibold">₹{item.price}</p>
                      </div>
                    </div>
                    <button type="button" onClick={() => void addToCart(item)} className="px-2.5 py-1 rounded-lg bg-brand-orange text-white text-[11px] font-semibold cursor-pointer shrink-0">
                      Add
                    </button>
                  </div>
                ))}
              </div>
            )}

            {msg.orders && msg.orders.length > 0 && (
              <div className="mt-2 space-y-2 max-w-lg w-full">
                {msg.orders.map((ord) => (
                  <div key={ord.id} className="bg-white rounded-2xl border border-gray-200 p-3 text-xs flex justify-between">
                    <span className="font-bold">Order #{ord.id} • {ord.status}</span>
                    <span className="font-semibold text-brand-orange">₹{ord.amount}</span>
                  </div>
                ))}
              </div>
            )}

            {msg.events && msg.events.length > 0 && (
              <div className="mt-2 space-y-2 max-w-lg w-full">
                {msg.events.map((ev, idx) => (
                  <div key={ev.id ?? idx} className="bg-white rounded-2xl border border-purple-200 p-3 text-xs flex justify-between gap-2">
                    <span className="font-bold text-ink-primary">{ev.event_name ?? ev.company_name}</span>
                    <span className="font-semibold text-catering-purple">{ev.status}</span>
                  </div>
                ))}
              </div>
            )}

            {msg.quickReplies && (
              <div className="flex flex-wrap gap-1.5 mt-2">
                {msg.quickReplies.map((qr) => (
                  <button
                    key={qr}
                    type="button"
                    onClick={() => void sendMessage(qr)}
                    className="px-3 py-1 rounded-full bg-white border border-gray-200 hover:border-brand-orange text-xs font-medium text-ink-secondary cursor-pointer"
                  >
                    {qr}
                  </button>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          void sendMessage(input);
        }}
        className="p-3 border-t border-gray-100 bg-white flex items-center gap-2"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask for dishes, orders, or catering..."
          className="flex-1 px-4 py-2.5 rounded-xl bg-gray-100 text-sm focus:outline-none focus:ring-2 focus:ring-brand-orange/30"
        />
        <button type="submit" disabled={loading} aria-label="Send message" className="p-2.5 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white cursor-pointer disabled:opacity-60">
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
};

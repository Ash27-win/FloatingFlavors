import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Bot, Phone } from 'lucide-react';

export const DeliverySupportPage: React.FC = () => {
  const navigate = useNavigate();

  return (
    <div className="max-w-xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={() => navigate(-1)}
          className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer"
        >
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">Help &amp; Support</h1>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <p className="text-sm text-ink-secondary">
          Need assistance with an active delivery, payout, or document verification?
        </p>

        <button
          type="button"
          onClick={() => navigate('/delivery/chat')}
          className="w-full py-3 rounded-xl bg-accent-teal hover:bg-teal-700 text-white font-semibold text-sm inline-flex items-center justify-center gap-2 cursor-pointer"
        >
          <Bot className="w-4 h-4" />
          <span>Chat with Support AI</span>
        </button>

        <a
          href="tel:+918000012345"
          className="w-full py-3 rounded-xl bg-gray-100 hover:bg-gray-200 text-ink-primary font-semibold text-sm inline-flex items-center justify-center gap-2"
        >
          <Phone className="w-4 h-4" />
          <span>Call Kitchen Dispatch</span>
        </a>
      </div>
    </div>
  );
};

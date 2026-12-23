import React from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { CheckCircle2, Home, ReceiptText } from 'lucide-react';

export const OrderSuccessPage: React.FC = () => {
  const { txnId = 'FF-000000', method = 'UPI' } = useParams();
  const navigate = useNavigate();

  return (
    <div className="max-w-md mx-auto py-10">
      <div className="bg-surface-card rounded-3xl border border-gray-200 p-8 text-center space-y-5 shadow-xs">
        <div className="w-16 h-16 rounded-full bg-green-100 text-admin-green-dark flex items-center justify-center mx-auto">
          <CheckCircle2 className="w-9 h-9" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-ink-primary">Order Confirmed!</h1>
          <p className="text-sm text-ink-secondary mt-1">
            Thank you for ordering with Floating Flavors.
          </p>
        </div>

        <div className="bg-gray-50 rounded-2xl p-4 text-xs space-y-2 text-left">
          <div className="flex justify-between">
            <span className="text-ink-muted">Transaction ID</span>
            <span className="font-bold text-ink-primary">{txnId}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-ink-muted">Payment Method</span>
            <span className="font-bold text-ink-primary">{method}</span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3 pt-2">
          <button
            type="button"
            onClick={() => navigate('/user/orders')}
            className="py-2.5 rounded-xl border border-gray-200 hover:bg-gray-50 text-xs font-semibold inline-flex items-center justify-center gap-1.5 cursor-pointer"
          >
            <ReceiptText className="w-4 h-4" />
            <span>View Orders</span>
          </button>
          <button
            type="button"
            onClick={() => navigate('/user/home')}
            className="py-2.5 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white text-xs font-semibold inline-flex items-center justify-center gap-1.5 cursor-pointer"
          >
            <Home className="w-4 h-4" />
            <span>Back to Home</span>
          </button>
        </div>
      </div>
    </div>
  );
};

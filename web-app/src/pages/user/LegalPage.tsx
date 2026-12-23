import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';

export const LegalPage: React.FC<{ type: 'terms' | 'privacy' }> = ({ type }) => {
  const navigate = useNavigate();
  const isTerms = type === 'terms';

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={() => navigate(-1)}
          className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer"
        >
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">
          {isTerms ? 'Terms of Service' : 'Privacy Policy'}
        </h1>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4 text-sm text-ink-secondary leading-relaxed">
        {isTerms ? (
          <>
            <p>
              Welcome to Floating Flavors. By placing food orders or booking catering services through our platform, you agree to provide accurate delivery and contact information.
            </p>
            <p>
              Catering &amp; corporate bookings require confirmation and advance menu selection. Order cancellations and modifications are subject to kitchen preparation status.
            </p>
          </>
        ) : (
          <>
            <p>
              Floating Flavors respects your privacy. We collect your name, contact details, delivery addresses, and order history solely to fulfill food orders, catering reservations, and live delivery tracking.
            </p>
            <p>
              Location data is used only during active order tracking and address selection. You may update your profile or request account deletion at any time in Settings.
            </p>
          </>
        )}
      </div>
    </div>
  );
};

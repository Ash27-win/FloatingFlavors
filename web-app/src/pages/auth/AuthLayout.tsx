import React from 'react';
import { ArrowLeft, UtensilsCrossed } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

interface AuthLayoutProps {
  title: string;
  subtitle: string;
  showBack?: boolean;
  backTo?: string;
  children: React.ReactNode;
}

export const AuthLayout: React.FC<AuthLayoutProps> = ({
  title,
  subtitle,
  showBack = false,
  backTo,
  children,
}) => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-surface-bg flex items-center justify-center p-4 md:p-6">
      <div className="w-full max-w-4xl bg-surface-card rounded-3xl shadow-sm border border-gray-200 overflow-hidden grid md:grid-cols-12">
        {/* Left Brand Panel (Desktop) */}
        <div className="hidden md:flex md:col-span-5 bg-linear-to-br from-brand-orange to-brand-orange-dark text-white p-8 flex-col justify-between">
          <div>
            <div className="w-11 h-11 rounded-2xl bg-white/20 backdrop-blur flex items-center justify-center mb-6">
              <UtensilsCrossed className="w-6 h-6 text-white" />
            </div>
            <h2 className="text-2xl font-bold leading-tight">Floating Flavors</h2>
            <p className="mt-2 text-sm text-white/90 leading-relaxed">
              Fresh gourmet meals, seamless catering bookings, and real-time delivery tracking across every role.
            </p>
          </div>
          <div className="space-y-2 text-xs text-white/80">
            <p>• Curated daily menu & customer reviews</p>
            <p>• Event & corporate catering management</p>
            <p>• Live GPS tracking & AI food assistant</p>
          </div>
        </div>

        {/* Right Form Panel */}
        <div className="md:col-span-7 p-6 sm:p-8 md:p-10 flex flex-col justify-center">
          <div className="mb-6">
            {showBack && (
              <button
                type="button"
                onClick={() => (backTo ? navigate(backTo) : navigate(-1))}
                className="inline-flex items-center gap-1.5 text-xs font-semibold text-ink-secondary hover:text-ink-primary mb-4 cursor-pointer"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>Back</span>
              </button>
            )}
            <div className="flex items-center gap-2.5 md:hidden mb-4">
              <img src="/app-icon.png" alt="Floating Flavors" className="w-8 h-8 rounded-xl object-cover shrink-0 bg-white" />
              <span className="font-bold text-sm text-ink-primary">Floating Flavors</span>
            </div>
            <h1 className="text-2xl font-bold text-ink-primary">{title}</h1>
            <p className="mt-1 text-sm text-ink-secondary">{subtitle}</p>
          </div>

          {children}
        </div>
      </div>
    </div>
  );
};

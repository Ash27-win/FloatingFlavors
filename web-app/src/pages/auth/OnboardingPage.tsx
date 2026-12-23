import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, CalendarCheck, MapPin, UtensilsCrossed } from 'lucide-react';

const SLIDES = [
  {
    title: 'Gourmet Meals, Delivered Hot',
    description: 'Explore chef-crafted bowls, tandoori platters, and refreshing coolers with real customer reviews.',
    icon: UtensilsCrossed,
    badge: 'Daily Menu',
  },
  {
    title: 'Effortless Event & Corporate Catering',
    description: 'Plan weddings, parties, or recurring office lunches with smart menu filters and instant quotes.',
    icon: CalendarCheck,
    badge: 'Catering & Events',
  },
  {
    title: 'Live GPS Tracking & AI Assistant',
    description: 'Follow your delivery partner in real time on the map or ask our AI assistant to build your order.',
    icon: MapPin,
    badge: 'Live Tracking',
  },
];

export const OnboardingPage: React.FC = () => {
  const [step, setStep] = useState(0);
  const navigate = useNavigate();
  const current = SLIDES[step];
  const Icon = current.icon;
  const isLast = step === SLIDES.length - 1;

  return (
    <div className="min-h-screen bg-surface-bg flex items-center justify-center p-4">
      <div className="w-full max-w-lg bg-surface-card rounded-3xl border border-gray-200 shadow-sm p-6 sm:p-8 flex flex-col justify-between min-h-[460px]">
        <div className="flex items-center justify-between">
          <span className="text-xs font-semibold uppercase tracking-wider px-3 py-1 rounded-full bg-brand-orange-soft text-brand-orange">
            {current.badge}
          </span>
          <button
            type="button"
            onClick={() => navigate('/login')}
            className="text-xs font-semibold text-ink-muted hover:text-ink-primary cursor-pointer"
          >
            Skip
          </button>
        </div>

        <div className="py-8 flex flex-col items-center text-center">
          <div className="w-24 h-24 rounded-3xl bg-brand-orange-soft text-brand-orange flex items-center justify-center mb-6">
            <Icon className="w-11 h-11" />
          </div>
          <h1 className="text-2xl font-bold text-ink-primary">{current.title}</h1>
          <p className="mt-3 text-sm text-ink-secondary max-w-sm leading-relaxed">
            {current.description}
          </p>
        </div>

        <div className="space-y-5">
          <div className="flex items-center justify-center gap-2">
            {SLIDES.map((slide, idx) => (
              <button
                key={slide.title}
                type="button"
                aria-label={`Slide ${idx + 1}`}
                onClick={() => setStep(idx)}
                className={`h-2 rounded-full transition-all cursor-pointer ${
                  idx === step ? 'w-8 bg-brand-orange' : 'w-2 bg-gray-300'
                }`}
              />
            ))}
          </div>

          <button
            type="button"
            onClick={() => (isLast ? navigate('/login') : setStep((s) => s + 1))}
            className="w-full py-3 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white font-semibold text-sm flex items-center justify-center gap-2 transition-colors cursor-pointer"
          >
            <span>{isLast ? 'Get Started' : 'Next'}</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
};

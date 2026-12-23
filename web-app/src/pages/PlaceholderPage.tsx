import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowRight, Layers } from 'lucide-react';

interface PlaceholderPageProps {
  title: string;
  subtitle: string;
  role?: string;
  quickLinks?: { label: string; to: string }[];
}

export const PlaceholderPage: React.FC<PlaceholderPageProps> = ({
  title,
  subtitle,
  role,
  quickLinks = [],
}) => {
  return (
    <div className="bg-surface-card rounded-2xl border border-gray-200 p-6 md:p-8 shadow-xs">
      <div className="flex items-start gap-4">
        <div className="w-11 h-11 rounded-2xl bg-brand-orange-soft text-brand-orange flex items-center justify-center shrink-0">
          <Layers className="w-5 h-5" />
        </div>
        <div className="space-y-2 flex-1">
          {role && (
            <span className="inline-block text-xs font-semibold uppercase tracking-wider text-brand-orange">
              {role} Module
            </span>
          )}
          <h1 className="text-xl md:text-2xl font-bold text-ink-primary">{title}</h1>
          <p className="text-sm text-ink-secondary max-w-2xl">{subtitle}</p>

          {quickLinks.length > 0 && (
            <div className="pt-4 flex flex-wrap gap-2">
              {quickLinks.map((link) => (
                <Link
                  key={link.to}
                  to={link.to}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold text-ink-primary transition-colors"
                >
                  <span>{link.label}</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

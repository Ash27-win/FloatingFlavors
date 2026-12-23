import React, { useEffect, useState } from 'react';
import { Building2, Check, Crown } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { MembershipPlan } from '../../types';

export const MembershipPage: React.FC = () => {
  const { user } = useSession();
  const [plans, setPlans] = useState<MembershipPlan[]>([]);
  const [loading, setLoading] = useState(true);
  const [activePlanName, setActivePlanName] = useState<string | null>(null);
  const [subscribingId, setSubscribingId] = useState<number | null>(null);

  useEffect(() => {
    if (!user?.id) return;
    setLoading(true);
    userFeaturesApi
      .getMembership(user.id)
      .then((res) => {
        const list = res.availablePlans ?? res.plans ?? [];
        setPlans(list);
        const currentName =
          res.currentPlan?.name ?? res.currentPlan?.plan_name ?? res.active_membership?.plan_name ?? null;
        setActivePlanName(currentName);
      })
      .catch(() => setPlans([]))
      .finally(() => setLoading(false));
  }, [user?.id]);

  const handleSubscribe = async (plan: MembershipPlan) => {
    if (!user?.id) return;
    setSubscribingId(plan.id);
    try {
      const sub = await userFeaturesApi.subscribeMembership(user.id, plan.id);
      if (sub.reference_id) {
        await userFeaturesApi.verifyMembershipPayment(sub.reference_id, 'SUCCESS');
      }
      setActivePlanName(plan.name);
    } finally {
      setSubscribingId(null);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-ink-primary">Membership Plans</h1>
        <p className="text-sm text-ink-secondary">
          Unlock free deliveries, catering discounts, and priority kitchen prep.
        </p>
      </div>

      {activePlanName && (
        <div className="rounded-3xl bg-linear-to-r from-amber-500 to-orange-500 text-white p-6 flex items-center justify-between gap-4 shadow-sm">
          <div>
            <span className="text-xs font-semibold uppercase tracking-wider bg-white/20 px-2.5 py-1 rounded-full">
              Active Membership
            </span>
            <h2 className="text-xl font-bold mt-2">{activePlanName}</h2>
            <p className="text-xs text-white/90 mt-1">Auto-benefits applied at checkout</p>
          </div>
          <Crown className="w-10 h-10 text-white/90 shrink-0" />
        </div>
      )}

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading membership plans...</div>
      ) : plans.length === 0 ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-3xl border border-gray-200">
          No membership plans available.
        </div>
      ) : (
        <div className="grid md:grid-cols-2 gap-5">
          {plans.map((plan) => {
            const isCurrent = activePlanName === plan.name;
            const benefitsList = Array.isArray(plan.benefits) ? plan.benefits : [];
            return (
              <div key={plan.id} className="bg-surface-card rounded-3xl border border-gray-200 p-6 flex flex-col justify-between gap-5">
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="w-10 h-10 rounded-2xl bg-amber-50 text-amber-600 flex items-center justify-center">
                      {plan.is_corporate ? <Building2 className="w-5 h-5" /> : <Crown className="w-5 h-5" />}
                    </div>
                    <span className="text-xs font-semibold px-3 py-1 rounded-full bg-gray-100 text-ink-secondary">
                      {plan.duration_days} Days
                    </span>
                  </div>
                  <div>
                    <h3 className="text-xl font-bold text-ink-primary">{plan.name}</h3>
                    <p className="text-xs text-ink-secondary mt-1">{plan.description}</p>
                  </div>
                  <p className="text-3xl font-bold text-ink-primary">
                    ₹{plan.price}
                    <span className="text-xs font-normal text-ink-muted"> / {plan.duration_days}d</span>
                  </p>
                  {benefitsList.length > 0 && (
                    <ul className="space-y-2 pt-2">
                      {benefitsList.map((b) => (
                        <li key={b} className="flex items-center gap-2 text-xs text-ink-secondary">
                          <Check className="w-4 h-4 text-admin-green-dark shrink-0" />
                          <span>{b}</span>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>

                <button
                  type="button"
                  disabled={isCurrent || subscribingId === plan.id}
                  onClick={() => void handleSubscribe(plan)}
                  className={`w-full py-3 rounded-xl text-sm font-semibold transition-colors cursor-pointer ${
                    isCurrent
                      ? 'bg-green-50 text-admin-green-dark cursor-default'
                      : 'bg-brand-orange hover:bg-brand-orange-dark text-white'
                  }`}
                >
                  {isCurrent ? 'Active Plan' : subscribingId === plan.id ? 'Activating...' : `Subscribe to ${plan.name}`}
                </button>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

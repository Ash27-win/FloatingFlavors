import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bike, ChevronRight, FileText, HelpCircle, LogOut, Star, User } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { deliveryApi, type DeliveryProfileData } from '../../services/deliveryApi';
import { resolveMediaUrl } from '../../services/httpClient';

export const DeliveryProfilePage: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useSession();
  const [profile, setProfile] = useState<DeliveryProfileData | null>(null);

  useEffect(() => {
    deliveryApi
      .getProfile()
      .then((res) => {
        if (res.success && res.profile) setProfile(res.profile);
      })
      .catch(() => {});
  }, []);

  const displayName = profile?.name || user?.name || 'Delivery Partner';
  const displayEmail = profile?.email || user?.email || '';
  const avatarUrl = resolveMediaUrl(profile?.profile_image);

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <h1 className="text-2xl font-bold text-ink-primary">Delivery Profile</h1>

      <div className="bg-surface-card rounded-3xl border border-gray-200 p-5 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="w-12 h-12 rounded-2xl bg-teal-50 text-accent-teal flex items-center justify-center font-bold text-lg overflow-hidden">
            {avatarUrl ? <img src={avatarUrl} alt={displayName} className="w-full h-full object-cover" /> : displayName.charAt(0)}
          </div>
          <div>
            <p className="text-base font-bold text-ink-primary">{displayName}</p>
            <p className="text-xs text-ink-muted">{displayEmail}</p>
            {profile && (
              <div className="flex items-center gap-2 mt-1 text-[11px] font-semibold text-accent-teal">
                <span className="inline-flex items-center gap-0.5">
                  <Star className="w-3 h-3 fill-amber-400 text-amber-400" />
                  {profile.rating.toFixed(1)}
                </span>
                <span>•</span>
                <span>{profile.tier} Tier</span>
                <span>•</span>
                <span>{profile.stats?.total_deliveries ?? 0} deliveries</span>
              </div>
            )}
          </div>
        </div>
        <button type="button" onClick={() => navigate('/delivery/profile/edit')} className="px-4 py-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold cursor-pointer">
          Edit
        </button>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 divide-y divide-gray-100 overflow-hidden">
        {[
          { label: 'Edit Profile', icon: User, to: '/delivery/profile/edit' },
          { label: 'Vehicle Information', icon: Bike, to: '/delivery/vehicle' },
          { label: 'Documents & Verification', icon: FileText, to: '/delivery/documents' },
          { label: 'Help & Support', icon: HelpCircle, to: '/delivery/support' },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <button key={item.to} type="button" onClick={() => navigate(item.to)} className="w-full p-4 flex items-center justify-between hover:bg-gray-50 cursor-pointer">
              <span className="flex items-center gap-3 text-sm font-medium text-ink-primary">
                <Icon className="w-4 h-4 text-accent-teal" />
                {item.label}
              </span>
              <ChevronRight className="w-4 h-4 text-ink-muted" />
            </button>
          );
        })}
      </div>

      <button
        type="button"
        onClick={() => {
          void logout().then(() => navigate('/login'));
        }}
        className="w-full py-3 rounded-2xl bg-white border border-gray-200 hover:bg-gray-50 text-sm font-semibold text-red-600 inline-flex items-center justify-center gap-2 cursor-pointer"
      >
        <LogOut className="w-4 h-4" />
        <span>Sign Out</span>
      </button>
    </div>
  );
};

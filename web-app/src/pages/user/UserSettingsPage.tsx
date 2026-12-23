import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Bell, ChevronRight, FileText, Globe, LogOut, MapPin, ReceiptText, Shield, Trash2, User } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { resolveMediaUrl } from '../../services/httpClient';
import { userFeaturesApi } from '../../services/userFeaturesApi';

export const UserSettingsPage: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useSession();
  const [notificationsEnabled, setNotificationsEnabled] = useState(true);
  const [language, setLanguage] = useState('English');
  const [profileName, setProfileName] = useState(user?.name ?? 'User');
  const [profilePhone, setProfilePhone] = useState('');
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);

  useEffect(() => {
    if (!user?.id) return;
    userFeaturesApi
      .getUserSettings(user.id)
      .then((res) => {
        if (res.data?.notifications_enabled !== undefined) {
          setNotificationsEnabled(Boolean(res.data.notifications_enabled));
        }
        if (res.data?.language) setLanguage(res.data.language);
      })
      .catch(() => {});

    userFeaturesApi
      .getProfile(user.id)
      .then((res) => {
        const d = res.data as { name?: string; phone?: string; profile_image?: string } | undefined;
        if (!d) return;
        if (d.name) setProfileName(d.name);
        if (d.phone) setProfilePhone(d.phone);
        if (d.profile_image) setAvatarUrl(resolveMediaUrl(d.profile_image));
      })
      .catch(() => {});
  }, [user?.id]);

  const handleToggleNotif = (next: boolean) => {
    setNotificationsEnabled(next);
    if (user?.id) void userFeaturesApi.toggleNotification(user.id, next).catch(() => {});
  };

  const handleLanguageChange = (next: string) => {
    setLanguage(next);
    if (user?.id) void userFeaturesApi.updateLanguage(user.id, next).catch(() => {});
  };

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const handleDeleteAccount = async () => {
    if (user?.id) {
      await userFeaturesApi.deleteAccount(user.id).catch(() => {});
    }
    await handleLogout();
  };

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div>
        <h1 className="text-2xl font-bold text-ink-primary">Settings</h1>
        <p className="text-sm text-ink-secondary">Manage your profile, addresses, and preferences</p>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 p-5 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="w-12 h-12 rounded-2xl bg-brand-orange-soft text-brand-orange flex items-center justify-center font-bold text-lg overflow-hidden">
            {avatarUrl ? <img src={avatarUrl} alt={profileName} className="w-full h-full object-cover" /> : profileName.charAt(0)}
          </div>
          <div>
            <p className="text-base font-bold text-ink-primary">{profileName}</p>
            <p className="text-xs text-ink-muted">{user?.email}{profilePhone ? ` • ${profilePhone}` : ''}</p>
          </div>
        </div>
        <button type="button" onClick={() => navigate('/user/settings/edit-profile')} className="px-4 py-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold cursor-pointer">
          Edit Profile
        </button>
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 divide-y divide-gray-100 overflow-hidden">
        {[
          { label: 'Edit Profile', icon: User, to: '/user/settings/edit-profile' },
          { label: 'Saved Addresses', icon: MapPin, to: '/user/settings/addresses' },
          { label: 'My Orders', icon: ReceiptText, to: '/user/orders' },
          { label: 'Terms of Service', icon: FileText, to: '/user/legal/terms' },
          { label: 'Privacy Policy', icon: Shield, to: '/user/legal/privacy' },
        ].map((item) => {
          const Icon = item.icon;
          return (
            <button key={item.to} type="button" onClick={() => navigate(item.to)} className="w-full p-4 flex items-center justify-between hover:bg-gray-50 transition-colors cursor-pointer">
              <span className="flex items-center gap-3 text-sm font-medium text-ink-primary">
                <Icon className="w-4 h-4 text-ink-muted" />
                {item.label}
              </span>
              <ChevronRight className="w-4 h-4 text-ink-muted" />
            </button>
          );
        })}
      </div>

      <div className="bg-surface-card rounded-3xl border border-gray-200 divide-y divide-gray-100 p-4 space-y-3">
        <div className="flex items-center justify-between pt-1">
          <span className="flex items-center gap-3 text-sm font-medium text-ink-primary">
            <Bell className="w-4 h-4 text-ink-muted" />
            Push Notifications
          </span>
          <input type="checkbox" checked={notificationsEnabled} onChange={(e) => handleToggleNotif(e.target.checked)} className="w-5 h-5 accent-brand-orange cursor-pointer" />
        </div>
        <div className="flex items-center justify-between pt-3">
          <span className="flex items-center gap-3 text-sm font-medium text-ink-primary">
            <Globe className="w-4 h-4 text-ink-muted" />
            Language
          </span>
          <select value={language} onChange={(e) => handleLanguageChange(e.target.value)} className="px-3 py-1.5 rounded-xl border border-gray-200 text-xs font-semibold bg-white">
            <option>English</option>
            <option>Hindi</option>
            <option>Kannada</option>
          </select>
        </div>
      </div>

      <div className="grid sm:grid-cols-2 gap-3">
        <button type="button" onClick={() => void handleLogout()} className="py-3 rounded-2xl bg-white border border-gray-200 hover:bg-gray-50 text-sm font-semibold text-ink-primary inline-flex items-center justify-center gap-2 cursor-pointer">
          <LogOut className="w-4 h-4" />
          <span>Sign Out</span>
        </button>
        <button type="button" onClick={() => void handleDeleteAccount()} className="py-3 rounded-2xl bg-red-50 border border-red-200 hover:bg-red-100 text-sm font-semibold text-red-700 inline-flex items-center justify-center gap-2 cursor-pointer">
          <Trash2 className="w-4 h-4" />
          <span>Delete Account</span>
        </button>
      </div>
    </div>
  );
};

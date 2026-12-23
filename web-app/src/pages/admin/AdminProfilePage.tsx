import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Camera, LogOut } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { adminApi } from '../../services/adminApi';
import { resolveMediaUrl } from '../../services/httpClient';

export const AdminProfilePage: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useSession();

  const [fullName, setFullName] = useState(user?.name ?? '');
  const [email, setEmail] = useState(user?.email ?? '');
  const [phone, setPhone] = useState('');
  const [businessName, setBusinessName] = useState('');
  const [address, setAddress] = useState('');
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [newOrderAlerts, setNewOrderAlerts] = useState(true);
  const [lowStockAlerts, setLowStockAlerts] = useState(true);
  const [saved, setSaved] = useState(false);

  const adminId = user?.id ?? 0;

  useEffect(() => {
    if (!adminId) return;
    adminApi
      .getSettings(adminId)
      .then((res) => {
        const d = res.data as Record<string, string | boolean | undefined> | undefined;
        if (!d) return;
        if (typeof d.full_name === 'string') setFullName(d.full_name);
        if (typeof d.email === 'string') setEmail(d.email);
        if (typeof d.phone === 'string') setPhone(d.phone);
        if (typeof d.business_name === 'string') setBusinessName(d.business_name);
        if (typeof d.address === 'string') setAddress(d.address);
        if (typeof d.avatar_url === 'string') setAvatarUrl(resolveMediaUrl(d.avatar_url));
        if (typeof d.new_order_alerts === 'boolean') setNewOrderAlerts(d.new_order_alerts);
        if (typeof d.low_stock_alerts === 'boolean') setLowStockAlerts(d.low_stock_alerts);
      })
      .catch(() => {});
  }, [adminId]);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!adminId) return;
    await adminApi.updateProfile({
      admin_id: adminId,
      full_name: fullName,
      email,
      phone,
      business_name: businessName,
      address,
    });
    await adminApi.updatePreferences({
      admin_id: adminId,
      new_order_alerts: newOrderAlerts ? 1 : 0,
      low_stock_alerts: lowStockAlerts ? 1 : 0,
    });
    setSaved(true);
    window.setTimeout(() => setSaved(false), 2500);
  };

  const handleAvatarUpload = async (file: File | undefined) => {
    if (!file || !adminId) return;
    const form = new FormData();
    form.append('admin_id', String(adminId));
    form.append('avatar', file);
    await adminApi.uploadAvatar(form);
  };

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <h1 className="text-2xl font-bold text-ink-primary">Admin Profile &amp; Settings</h1>

      <form onSubmit={(e) => void handleSave(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl bg-brand-orange-soft text-brand-orange flex items-center justify-center font-bold text-2xl overflow-hidden">
            {avatarUrl ? <img src={avatarUrl} alt={fullName} className="w-full h-full object-cover" /> : fullName.charAt(0) || 'A'}
          </div>
          <label className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold cursor-pointer">
            <Camera className="w-4 h-4" />
            <span>Update Avatar</span>
            <input type="file" accept="image/*" className="hidden" onChange={(e) => void handleAvatarUpload(e.target.files?.[0])} />
          </label>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Admin Name</label>
            <input type="text" value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Email</label>
            <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Phone</label>
            <input type="tel" value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Business Name</label>
            <input type="text" value={businessName} onChange={(e) => setBusinessName(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Kitchen Address</label>
            <input type="text" value={address} onChange={(e) => setAddress(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
        </div>

        <div className="pt-2 space-y-2.5">
          <label className="flex items-center justify-between p-3 rounded-2xl bg-gray-50 cursor-pointer">
            <span className="text-sm font-medium">New Order Alerts</span>
            <input type="checkbox" checked={newOrderAlerts} onChange={(e) => setNewOrderAlerts(e.target.checked)} className="w-5 h-5 accent-brand-orange" />
          </label>
          <label className="flex items-center justify-between p-3 rounded-2xl bg-gray-50 cursor-pointer">
            <span className="text-sm font-medium">Low Stock Alerts</span>
            <input type="checkbox" checked={lowStockAlerts} onChange={(e) => setLowStockAlerts(e.target.checked)} className="w-5 h-5 accent-brand-orange" />
          </label>
        </div>

        {saved && <p className="text-xs font-semibold text-admin-green-dark">Settings saved!</p>}

        <div className="flex flex-col sm:flex-row gap-3 pt-2">
          <button type="submit" className="flex-1 py-3 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white font-semibold text-sm cursor-pointer">
            Save Settings
          </button>
          <button
            type="button"
            onClick={() => {
              void logout().then(() => navigate('/login'));
            }}
            className="px-5 py-3 rounded-xl bg-gray-100 hover:bg-gray-200 text-sm font-semibold inline-flex items-center justify-center gap-2 cursor-pointer"
          >
            <LogOut className="w-4 h-4" />
            <span>Sign Out</span>
          </button>
        </div>
      </form>
    </div>
  );
};

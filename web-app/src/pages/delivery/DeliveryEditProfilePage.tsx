import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Camera } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { deliveryApi } from '../../services/deliveryApi';
import { resolveMediaUrl } from '../../services/httpClient';

export const DeliveryEditProfilePage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();

  const [name, setName] = useState(user?.name ?? '');
  const [email, setEmail] = useState(user?.email ?? '');
  const [phone, setPhone] = useState('');
  const [emergencyContact, setEmergencyContact] = useState('');
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [photoFile, setPhotoFile] = useState<File | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    deliveryApi
      .getProfile()
      .then((res) => {
        const d = res.profile;
        if (!d) return;
        if (d.name) setName(d.name);
        if (d.email) setEmail(d.email);
        if (d.phone) setPhone(d.phone);
        if (d.emergency_contact) setEmergencyContact(d.emergency_contact);
        if (d.profile_image) setAvatarUrl(resolveMediaUrl(d.profile_image));
      })
      .catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    const form = new FormData();
    form.append('name', name);
    form.append('email', email);
    form.append('phone', phone);
    form.append('emergency_contact', emergencyContact);
    if (photoFile) form.append('profile_image', photoFile);
    await deliveryApi.updateProfile(form).catch(() => {});
    setSaving(false);
    navigate('/delivery/profile');
  };

  return (
    <div className="max-w-xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">Edit Delivery Profile</h1>
      </div>

      <form onSubmit={(e) => void handleSubmit(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl bg-teal-50 text-accent-teal flex items-center justify-center font-bold text-2xl overflow-hidden">
            {avatarUrl ? <img src={avatarUrl} alt={name} className="w-full h-full object-cover" /> : name.charAt(0) || 'D'}
          </div>
          <label className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold cursor-pointer">
            <Camera className="w-4 h-4" />
            <span>{photoFile ? photoFile.name : 'Change Photo'}</span>
            <input type="file" accept="image/*" className="hidden" onChange={(e) => setPhotoFile(e.target.files?.[0] ?? null)} />
          </label>
        </div>

        <div>
          <label className="block text-xs font-semibold text-ink-secondary mb-1">Full Name</label>
          <input type="text" value={name} onChange={(e) => setName(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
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
          <label className="block text-xs font-semibold text-ink-secondary mb-1">Emergency Contact</label>
          <input type="tel" value={emergencyContact} onChange={(e) => setEmergencyContact(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
        </div>

        <button type="submit" disabled={saving} className="w-full py-3 rounded-xl bg-accent-teal hover:bg-teal-700 text-white font-semibold text-sm cursor-pointer disabled:opacity-60">
          {saving ? 'Saving...' : 'Save Profile'}
        </button>
      </form>
    </div>
  );
};

import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Camera } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { resolveMediaUrl } from '../../services/httpClient';
import { userFeaturesApi } from '../../services/userFeaturesApi';

interface ProfileResponseData {
  name?: string;
  phone?: string;
  alt_phone?: string;
  profile_image?: string;
  address?: {
    pincode?: string;
    city?: string;
    house?: string;
    area?: string;
    landmark?: string;
  } | null;
}

export const EditProfilePage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();

  const [name, setName] = useState(user?.name ?? '');
  const [phone, setPhone] = useState('');
  const [altPhone, setAltPhone] = useState('');
  const [city, setCity] = useState('');
  const [pincode, setPincode] = useState('');
  const [house, setHouse] = useState('');
  const [area, setArea] = useState('');
  const [landmark, setLandmark] = useState('');
  const [avatarUrl, setAvatarUrl] = useState<string | null>(null);
  const [photoFile, setPhotoFile] = useState<File | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!user?.id) return;
    userFeaturesApi
      .getProfile(user.id)
      .then((res) => {
        const d = res.data as ProfileResponseData | undefined;
        if (!d) return;
        if (d.name) setName(d.name);
        if (d.phone) setPhone(d.phone);
        if (d.alt_phone) setAltPhone(d.alt_phone);
        if (d.profile_image) setAvatarUrl(resolveMediaUrl(d.profile_image));
        if (d.address) {
          if (d.address.city) setCity(d.address.city);
          if (d.address.pincode) setPincode(d.address.pincode);
          if (d.address.house) setHouse(d.address.house);
          if (d.address.area) setArea(d.address.area);
          if (d.address.landmark) setLandmark(d.address.landmark);
        }
      })
      .catch(() => {});
  }, [user?.id]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user?.id) return;
    setSaving(true);
    const form = new FormData();
    form.append('user_id', String(user.id));
    form.append('name', name);
    form.append('phone', phone);
    if (altPhone) form.append('alt_phone', altPhone);
    form.append('pincode', pincode);
    form.append('city', city);
    form.append('house', house);
    form.append('area', area);
    if (landmark) form.append('landmark', landmark);
    if (photoFile) form.append('profile_image', photoFile);
    await userFeaturesApi.updateProfileMultipart(form).catch(() => {});
    setSaving(false);
    navigate('/user/settings');
  };

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">Edit Profile</h1>
      </div>

      <form onSubmit={(e) => void handleSubmit(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <div className="flex items-center gap-4">
          <div className="w-16 h-16 rounded-2xl bg-brand-orange-soft text-brand-orange flex items-center justify-center font-bold text-2xl overflow-hidden">
            {avatarUrl ? <img src={avatarUrl} alt={name} className="w-full h-full object-cover" /> : name.charAt(0) || 'U'}
          </div>
          <label className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold cursor-pointer">
            <Camera className="w-4 h-4" />
            <span>{photoFile ? photoFile.name : 'Change Photo'}</span>
            <input type="file" accept="image/*" className="hidden" onChange={(e) => setPhotoFile(e.target.files?.[0] ?? null)} />
          </label>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Full Name</label>
            <input type="text" value={name} onChange={(e) => setName(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Phone</label>
            <input type="tel" value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Alternate Phone</label>
            <input type="tel" value={altPhone} onChange={(e) => setAltPhone(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Pincode</label>
            <input type="text" value={pincode} onChange={(e) => setPincode(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">City</label>
            <input type="text" value={city} onChange={(e) => setCity(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">House / Flat</label>
            <input type="text" value={house} onChange={(e) => setHouse(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Area / Street</label>
            <input type="text" value={area} onChange={(e) => setArea(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Landmark</label>
            <input type="text" value={landmark} onChange={(e) => setLandmark(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
        </div>

        <button type="submit" disabled={saving} className="w-full py-3 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white font-semibold text-sm cursor-pointer disabled:opacity-60">
          {saving ? 'Saving...' : 'Save Changes'}
        </button>
      </form>
    </div>
  );
};

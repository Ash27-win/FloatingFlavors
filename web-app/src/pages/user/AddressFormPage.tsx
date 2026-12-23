import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { userFeaturesApi } from '../../services/userFeaturesApi';

export const AddressFormPage: React.FC<{ mode: 'add' | 'edit' }> = ({ mode }) => {
  const { addressId } = useParams();
  const navigate = useNavigate();
  const { user } = useSession();

  const [label, setLabel] = useState('Home');
  const [house, setHouse] = useState('');
  const [area, setArea] = useState('');
  const [city, setCity] = useState('');
  const [pincode, setPincode] = useState('');
  const [landmark, setLandmark] = useState('');
  const [isDefault, setIsDefault] = useState(0);
  const [coords, setCoords] = useState({ lat: 12.9784, lng: 77.6408 });
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (mode !== 'edit' || !user?.id || !addressId) return;
    userFeaturesApi
      .getAddresses(user.id)
      .then((res) => {
        const found = (res.data ?? []).find((a) => String(a.id) === String(addressId));
        if (!found) return;
        setLabel(found.label);
        setHouse(found.house);
        setArea(found.area);
        setCity(found.city);
        setPincode(found.pincode);
        setLandmark(found.landmark ?? '');
        setIsDefault(Number(found.is_default) || 0);
        setCoords({ lat: Number(found.latitude) || 12.9784, lng: Number(found.longitude) || 77.6408 });
      })
      .catch(() => {});
  }, [mode, user?.id, addressId]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!user?.id) return;
    setSaving(true);
    if (mode === 'add') {
      await userFeaturesApi
        .addAddress({
          user_id: user.id,
          label,
          house,
          area,
          pincode,
          city,
          landmark: landmark || null,
          latitude: coords.lat,
          longitude: coords.lng,
        })
        .catch(() => {});
    } else if (addressId) {
      await userFeaturesApi
        .updateAddress({
          address_id: Number(addressId),
          user_id: user.id,
          label,
          house,
          area,
          pincode,
          city,
          landmark: landmark || null,
          is_default: isDefault,
          latitude: coords.lat,
          longitude: coords.lng,
        })
        .catch(() => {});
    }
    setSaving(false);
    navigate('/user/settings/addresses');
  };

  return (
    <div className="max-w-xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">{mode === 'add' ? 'Add Address' : 'Edit Address'}</h1>
      </div>

      <form onSubmit={(e) => void handleSubmit(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <div>
          <label className="block text-xs font-semibold text-ink-secondary mb-1.5">Address Label</label>
          <div className="flex gap-2">
            {['Home', 'Office', 'Other'].map((l) => (
              <button
                key={l}
                type="button"
                onClick={() => setLabel(l)}
                className={`px-4 py-1.5 rounded-full text-xs font-semibold border cursor-pointer ${
                  label === l ? 'bg-brand-orange text-white border-brand-orange' : 'bg-white border-gray-200'
                }`}
              >
                {l}
              </button>
            ))}
          </div>
        </div>

        <div className="grid sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-ink-secondary mb-1">House / Flat / Building</label>
            <input type="text" required value={house} onChange={(e) => setHouse(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Area / Street</label>
            <input type="text" required value={area} onChange={(e) => setArea(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">City</label>
            <input type="text" required value={city} onChange={(e) => setCity(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Pincode</label>
            <input type="text" required value={pincode} onChange={(e) => setPincode(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Landmark (Optional)</label>
            <input type="text" value={landmark} onChange={(e) => setLandmark(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
        </div>

        <button type="submit" disabled={saving} className="w-full py-3 rounded-xl bg-brand-orange hover:bg-brand-orange-dark text-white font-semibold text-sm cursor-pointer disabled:opacity-60">
          {saving ? 'Saving...' : mode === 'add' ? 'Save Address' : 'Update Address'}
        </button>
      </form>
    </div>
  );
};

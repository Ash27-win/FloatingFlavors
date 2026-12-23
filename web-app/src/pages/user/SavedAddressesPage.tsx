import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, MapPin, Pencil, Plus, Trash2 } from 'lucide-react';
import { useSession } from '../../context/SessionContext';
import { userFeaturesApi } from '../../services/userFeaturesApi';
import type { UserAddress } from '../../types';

export const SavedAddressesPage: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useSession();
  const [addresses, setAddresses] = useState<UserAddress[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user?.id) return;
    setLoading(true);
    userFeaturesApi
      .getAddresses(user.id)
      .then((res) => setAddresses(res.data ?? []))
      .catch(() => setAddresses([]))
      .finally(() => setLoading(false));
  }, [user?.id]);

  const setDefault = (id: number) => {
    setAddresses((prev) => prev.map((a) => ({ ...a, is_default: a.id === id ? 1 : 0 })));
    if (user?.id) void userFeaturesApi.setDefaultAddress(id, user.id).catch(() => {});
  };

  const remove = (id: number) => {
    setAddresses((prev) => prev.filter((a) => a.id !== id));
    void userFeaturesApi.deleteAddress(id).catch(() => {});
  };

  return (
    <div className="max-w-2xl mx-auto space-y-5">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
            <ArrowLeft className="w-4 h-4" />
          </button>
          <h1 className="text-xl font-bold text-ink-primary">Saved Addresses</h1>
        </div>
        <button type="button" onClick={() => navigate('/user/settings/addresses/add')} className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-brand-orange text-white text-xs font-semibold cursor-pointer">
          <Plus className="w-4 h-4" />
          <span>Add Address</span>
        </button>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading addresses...</div>
      ) : addresses.length === 0 ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
          No saved addresses yet. Click &quot;Add Address&quot; to create one.
        </div>
      ) : (
        <div className="space-y-3">
          {addresses.map((addr) => (
            <div key={addr.id} className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex items-start justify-between gap-4">
              <div className="flex items-start gap-3">
                <MapPin className="w-5 h-5 text-brand-orange mt-0.5 shrink-0" />
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-sm font-bold text-ink-primary">{addr.label}</h2>
                    {Number(addr.is_default) === 1 && (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-green-50 text-admin-green-dark text-[10px] font-bold">
                        <CheckCircle2 className="w-3 h-3" /> Default
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-ink-secondary mt-1">
                    {addr.house}, {addr.area}, {addr.city} - {addr.pincode}
                  </p>
                  {Number(addr.is_default) !== 1 && (
                    <button type="button" onClick={() => setDefault(addr.id)} className="mt-2 text-xs font-semibold text-accent-teal hover:underline cursor-pointer">
                      Set as Default
                    </button>
                  )}
                </div>
              </div>

              <div className="flex items-center gap-1">
                <button type="button" aria-label="Edit address" onClick={() => navigate(`/user/settings/addresses/edit/${addr.id}`)} className="p-2 rounded-xl hover:bg-gray-100 text-ink-secondary cursor-pointer">
                  <Pencil className="w-4 h-4" />
                </button>
                <button type="button" aria-label="Delete address" onClick={() => remove(addr.id)} className="p-2 rounded-xl hover:bg-red-50 text-ink-muted hover:text-red-600 cursor-pointer">
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

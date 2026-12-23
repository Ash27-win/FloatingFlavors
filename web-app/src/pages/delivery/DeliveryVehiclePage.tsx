import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Upload } from 'lucide-react';
import { deliveryApi } from '../../services/deliveryApi';

export const DeliveryVehiclePage: React.FC = () => {
  const navigate = useNavigate();
  const [type, setType] = useState('Two-Wheeler');
  const [model, setModel] = useState('');
  const [number, setNumber] = useState('');
  const [year, setYear] = useState('');
  const [insuranceExpiry, setInsuranceExpiry] = useState('');
  const [vehiclePhoto, setVehiclePhoto] = useState<File | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    deliveryApi
      .getVehicleInfo()
      .then((res) => {
        if (!res.success || !res.data) return;
        if (res.data.type) setType(res.data.type);
        if (res.data.model) setModel(res.data.model);
        if (res.data.number) setNumber(res.data.number);
        if (res.data.year) setYear(res.data.year);
        if (res.data.insurance_expiry) setInsuranceExpiry(res.data.insurance_expiry);
      })
      .catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    await deliveryApi
      .updateVehicleInfo({
        vehicle_type: type,
        model_name: model,
        vehicle_number: number,
        registration_year: year,
        insurance_expiry_date: insuranceExpiry,
      })
      .catch(() => {});

    if (vehiclePhoto) {
      const form = new FormData();
      form.append('vehicle_type', type);
      form.append('vehicleImage', vehiclePhoto);
      await deliveryApi.updateVehicleImage(form).catch(() => {});
    }

    setSaving(false);
    navigate('/delivery/profile');
  };

  return (
    <div className="max-w-xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">Vehicle Information</h1>
      </div>

      <form onSubmit={(e) => void handleSubmit(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Vehicle Type</label>
            <select value={type} onChange={(e) => setType(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm bg-white">
              <option>Two-Wheeler</option>
              <option>Electric Scooter</option>
              <option>Car / Van</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Model Name</label>
            <input type="text" value={model} onChange={(e) => setModel(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Registration Number</label>
            <input type="text" value={number} onChange={(e) => setNumber(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Year</label>
            <input type="text" value={year} onChange={(e) => setYear(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div className="sm:col-span-2">
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Insurance Expiry</label>
            <input type="date" value={insuranceExpiry} onChange={(e) => setInsuranceExpiry(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
        </div>

        <label className="border-2 border-dashed border-gray-300 rounded-2xl p-5 flex flex-col items-center justify-center gap-1.5 text-xs text-ink-muted hover:border-accent-teal cursor-pointer">
          <Upload className="w-5 h-5 text-accent-teal" />
          <span>{vehiclePhoto ? vehiclePhoto.name : 'Upload vehicle photo'}</span>
          <input type="file" accept="image/*" className="hidden" onChange={(e) => setVehiclePhoto(e.target.files?.[0] ?? null)} />
        </label>

        <button type="submit" disabled={saving} className="w-full py-3 rounded-xl bg-accent-teal hover:bg-teal-700 text-white font-semibold text-sm cursor-pointer disabled:opacity-60">
          {saving ? 'Updating...' : 'Update Vehicle Info'}
        </button>
      </form>
    </div>
  );
};

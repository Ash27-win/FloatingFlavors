import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { ArrowLeft, Upload } from 'lucide-react';
import { adminApi } from '../../services/adminApi';

export const AdminFoodFormPage: React.FC<{ mode: 'add' | 'edit' }> = ({ mode }) => {
  const { id } = useParams();
  const navigate = useNavigate();

  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [price, setPrice] = useState('');
  const [category, setCategory] = useState('Main Course');
  const [stock, setStock] = useState('20');
  const [isAvailable, setIsAvailable] = useState(true);
  const [imageFile, setImageFile] = useState<File | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (mode !== 'edit' || !id) return;
    adminApi
      .getMenu()
      .then((res) => {
        const found = (res.data ?? []).find((m) => String(m.id) === String(id));
        if (!found) return;
        setName(found.name);
        setDescription(found.description ?? '');
        setPrice(found.price);
        setCategory(found.category);
        setStock(found.stock);
        setIsAvailable(found.is_available === '1');
      })
      .catch(() => {});
  }, [mode, id]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    const form = new FormData();
    if (mode === 'edit' && id) form.append('id', id);
    form.append('name', name);
    form.append('description', description);
    form.append('price', price);
    form.append('category', category);
    form.append('stock', stock);
    form.append('is_available', isAvailable ? '1' : '0');
    if (imageFile) form.append('image', imageFile);

    try {
      if (mode === 'add') await adminApi.addMenuItem(form);
      else await adminApi.updateMenuItem(form);
      navigate('/admin/menu');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">
          {mode === 'add' ? 'Add New Food Item' : `Edit Food #${id}`}
        </h1>
      </div>

      <form onSubmit={(e) => void handleSubmit(e)} className="bg-surface-card rounded-3xl border border-gray-200 p-6 space-y-4">
        <div>
          <label className="block text-xs font-semibold text-ink-secondary mb-1">Dish Name</label>
          <input type="text" required value={name} onChange={(e) => setName(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
        </div>

        <div>
          <label className="block text-xs font-semibold text-ink-secondary mb-1">Description</label>
          <textarea rows={3} required value={description} onChange={(e) => setDescription(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Price (₹)</label>
            <input type="number" required min={1} value={price} onChange={(e) => setPrice(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div>
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Stock</label>
            <input type="number" required min={0} value={stock} onChange={(e) => setStock(e.target.value)} className="w-full px-3.5 py-2.5 rounded-xl border border-gray-200 text-sm" />
          </div>
          <div className="col-span-2 sm:col-span-1">
            <label className="block text-xs font-semibold text-ink-secondary mb-1">Category</label>
            <select value={category} onChange={(e) => setCategory(e.target.value)} className="w-full px-3 py-2.5 rounded-xl border border-gray-200 text-sm bg-white">
              <option>Main Course</option>
              <option>Starters</option>
              <option>Desserts</option>
              <option>Beverages</option>
            </select>
          </div>
        </div>

        <label className="flex items-center justify-between p-3.5 rounded-2xl bg-gray-50 border border-gray-200 cursor-pointer">
          <span className="text-sm font-medium text-ink-primary">Available for Ordering</span>
          <input type="checkbox" checked={isAvailable} onChange={(e) => setIsAvailable(e.target.checked)} className="w-5 h-5 accent-admin-green-dark" />
        </label>

        <label className="border-2 border-dashed border-gray-300 rounded-2xl p-5 flex flex-col items-center justify-center gap-1.5 text-xs text-ink-muted hover:border-brand-orange cursor-pointer">
          <Upload className="w-5 h-5 text-brand-orange" />
          <span>{imageFile ? imageFile.name : 'Upload dish photo (optional)'}</span>
          <input type="file" accept="image/*" className="hidden" onChange={(e) => setImageFile(e.target.files?.[0] ?? null)} />
        </label>

        <button type="submit" disabled={saving} className="w-full py-3 rounded-xl bg-admin-green-dark hover:bg-admin-green text-white font-semibold text-sm cursor-pointer disabled:opacity-60">
          {saving ? 'Saving...' : mode === 'add' ? 'Create Menu Item' : 'Save Changes'}
        </button>
      </form>
    </div>
  );
};

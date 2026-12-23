import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Pencil, Plus, Trash2 } from 'lucide-react';
import { FoodImage } from '../../components/common/FoodImage';
import { adminApi } from '../../services/adminApi';
import type { MenuItem } from '../../types';

export const AdminMenuPage: React.FC = () => {
  const navigate = useNavigate();
  const [items, setItems] = useState<MenuItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    adminApi
      .getMenu()
      .then((res) => setItems(res.data ?? []))
      .catch(() => setItems([]))
      .finally(() => setLoading(false));
  }, []);

  const toggleAvailability = (id: string) => {
    const current = items.find((i) => i.id === id);
    const nextVal = current?.is_available === '1' ? 0 : 1;
    setItems((prev) => prev.map((i) => (i.id === id ? { ...i, is_available: String(nextVal) } : i)));
    void adminApi.updateMenuAvailability(id, nextVal).catch(() => {});
  };

  const deleteItem = (id: string) => {
    setItems((prev) => prev.filter((i) => i.id !== id));
    void adminApi.deleteMenuItem(id).catch(() => {});
  };

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink-primary">Menu &amp; Inventory</h1>
          <p className="text-sm text-ink-secondary">Manage dishes, stock counts, and availability</p>
        </div>
        <button type="button" onClick={() => navigate('/admin/menu/add')} className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl bg-admin-green-dark hover:bg-admin-green text-white text-xs font-semibold cursor-pointer">
          <Plus className="w-4 h-4" />
          <span>Add Food</span>
        </button>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading menu items...</div>
      ) : items.length === 0 ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
          No menu items found.
        </div>
      ) : (
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {items.map((item) => {
            const available = item.is_available === '1';
            return (
              <div key={item.id} className="bg-surface-card rounded-2xl border border-gray-200 p-4 space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="w-11 h-11 rounded-2xl bg-orange-50 text-brand-orange flex items-center justify-center shrink-0 overflow-hidden">
                      <FoodImage src={item.image_full ?? item.image_url} alt={item.name} iconClassName="w-5 h-5" />
                    </div>
                    <div className="min-w-0">
                      <h2 className="text-sm font-bold text-ink-primary truncate">{item.name}</h2>
                      <p className="text-xs text-ink-muted">{item.category} • Stock: {item.stock}</p>
                    </div>
                  </div>
                  <span className="text-sm font-bold text-ink-primary">₹{item.price}</span>
                </div>

                <p className="text-xs text-ink-secondary line-clamp-2">{item.description}</p>

                <div className="pt-2 border-t border-gray-100 flex items-center justify-between gap-2">
                  <button
                    type="button"
                    onClick={() => toggleAvailability(item.id)}
                    className={`px-3 py-1 rounded-full text-xs font-semibold cursor-pointer ${
                      available ? 'bg-green-50 text-admin-green-dark' : 'bg-gray-100 text-ink-muted'
                    }`}
                  >
                    {available ? 'Available' : 'Hidden'}
                  </button>
                  <div className="flex items-center gap-1">
                    <button type="button" aria-label="Edit item" onClick={() => navigate(`/admin/menu/edit/${item.id}`)} className="p-2 rounded-xl hover:bg-gray-100 text-ink-secondary cursor-pointer">
                      <Pencil className="w-4 h-4" />
                    </button>
                    <button type="button" aria-label="Delete item" onClick={() => deleteItem(item.id)} className="p-2 rounded-xl hover:bg-red-50 text-ink-muted hover:text-red-600 cursor-pointer">
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

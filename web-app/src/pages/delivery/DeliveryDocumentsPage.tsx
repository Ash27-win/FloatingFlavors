import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, Clock, ExternalLink, Upload } from 'lucide-react';
import { deliveryApi } from '../../services/deliveryApi';
import { resolveMediaUrl } from '../../services/httpClient';
import type { DeliveryDocument } from '../../types';

type RichDocument = DeliveryDocument & { title?: string; rejection_reason?: string | null };

export const DeliveryDocumentsPage: React.FC = () => {
  const navigate = useNavigate();
  const [docs, setDocs] = useState<RichDocument[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    deliveryApi
      .getDocuments()
      .then((res) => setDocs(res.success && res.documents ? (res.documents as RichDocument[]) : []))
      .catch(() => setDocs([]))
      .finally(() => setLoading(false));
  }, []);

  const handleUpload = async (type: string, file: File | undefined) => {
    if (!file) return;
    setDocs((prev) => prev.map((d) => (d.type === type ? { ...d, status: 'PENDING' } : d)));
    const form = new FormData();
    form.append('document_type', type);
    form.append('document_file', file);
    await deliveryApi.uploadDocument(form).catch(() => {});
  };

  return (
    <div className="max-w-xl mx-auto space-y-5">
      <div className="flex items-center gap-3">
        <button type="button" onClick={() => navigate(-1)} className="p-2 rounded-xl bg-white border border-gray-200 hover:bg-gray-50 cursor-pointer">
          <ArrowLeft className="w-4 h-4" />
        </button>
        <h1 className="text-xl font-bold text-ink-primary">Partner Documents</h1>
      </div>

      {loading ? (
        <div className="p-8 text-center text-sm text-ink-muted">Loading documents...</div>
      ) : docs.length === 0 ? (
        <div className="p-8 text-center text-sm text-ink-muted bg-surface-card rounded-2xl border border-gray-200">
          No documents found.
        </div>
      ) : (
        <div className="space-y-3">
          {docs.map((doc) => {
            const verified = doc.status === 'VERIFIED';
            const docUrl = resolveMediaUrl(doc.document_url);
            return (
              <div key={doc.type} className="bg-surface-card rounded-2xl border border-gray-200 p-4 flex items-center justify-between gap-4">
                <div className="flex items-center gap-3">
                  {verified ? (
                    <CheckCircle2 className="w-5 h-5 text-admin-green-dark shrink-0" />
                  ) : (
                    <Clock className="w-5 h-5 text-amber-500 shrink-0" />
                  )}
                  <div>
                    <p className="text-sm font-bold text-ink-primary">{doc.title ?? doc.type}</p>
                    <p className="text-xs text-ink-muted">Status: {doc.status.replace(/_/g, ' ')}</p>
                    {doc.rejection_reason && <p className="text-xs text-red-600 mt-0.5">{doc.rejection_reason}</p>}
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  {docUrl && (
                    <a href={docUrl} target="_blank" rel="noreferrer" className="p-2 rounded-xl bg-gray-100 hover:bg-gray-200 text-ink-secondary">
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  )}
                  <label className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold cursor-pointer">
                    <Upload className="w-3.5 h-3.5" />
                    <span>Upload</span>
                    <input type="file" className="hidden" onChange={(e) => void handleUpload(doc.type, e.target.files?.[0])} />
                  </label>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

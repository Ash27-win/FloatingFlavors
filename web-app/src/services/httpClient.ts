import { tokenStorage } from './tokenStorage';

export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '/api').replace(/\/+$/, '');
export const CHATBOT_BASE_URL = (import.meta.env.VITE_CHATBOT_BASE_URL || '/chatbot').replace(/\/+$/, '');

let refreshPromise: Promise<string | null> | null = null;

async function refreshAccessToken(): Promise<string | null> {
  if (refreshPromise) return refreshPromise;

  refreshPromise = (async () => {
    const refreshToken = tokenStorage.getRefreshToken();
    if (!refreshToken) return null;

    try {
      const res = await fetch(`${API_BASE_URL}/refresh_token.php`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ refresh_token: refreshToken }),
      });

      if (!res.ok) return null;
      const json = (await res.json()) as { success?: boolean; access_token?: string };
      if (json.success && json.access_token) {
        tokenStorage.saveTokens(json.access_token, refreshToken);
        return json.access_token;
      }
      return null;
    } catch {
      return null;
    } finally {
      refreshPromise = null;
    }
  })();

  return refreshPromise;
}

export interface RequestOptions extends RequestInit {
  baseUrl?: string;
  skipAuth?: boolean;
}

async function coreRequest<T>(path: string, options: RequestOptions = {}, retried = false): Promise<T> {
  const baseUrl = (options.baseUrl ?? API_BASE_URL).replace(/\/+$/, '');
  const cleanPath = path.replace(/^\/+/, '');
  const url = `${baseUrl}/${cleanPath}`;

  const headers = new Headers(options.headers);
  if (!options.skipAuth) {
    const token = tokenStorage.getAccessToken();
    if (token) {
      headers.set('Authorization', `Bearer ${token}`);
    }
  }

  const res = await fetch(url, {
    ...options,
    headers,
    credentials: 'include',
  });

  if (res.status === 401 && !retried && !options.skipAuth) {
    const newAccessToken = await refreshAccessToken();
    if (newAccessToken) {
      return coreRequest<T>(path, options, true);
    }
    tokenStorage.clearAll();
    window.dispatchEvent(new CustomEvent('ff:auth-expired'));
  }

  if (!res.ok) {
    let message = `HTTP ${res.status}`;
    try {
      const errBody = (await res.json()) as { message?: string };
      if (errBody?.message) message = errBody.message;
    } catch {
      // ignore non-json error body
    }
    throw new Error(message);
  }

  const text = await res.text();
  if (!text) return {} as T;
  return JSON.parse(text) as T;
}

export const httpClient = {
  get<T>(path: string, options?: RequestOptions): Promise<T> {
    return coreRequest<T>(path, { ...options, method: 'GET' });
  },

  postJson<T>(path: string, body: unknown, options?: RequestOptions): Promise<T> {
    return coreRequest<T>(path, {
      ...options,
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...(options?.headers || {}) },
      body: JSON.stringify(body),
    });
  },

  postForm<T>(path: string, params: Record<string, string | number | boolean | null | undefined>, options?: RequestOptions): Promise<T> {
    const form = new URLSearchParams();
    Object.entries(params).forEach(([key, val]) => {
      if (val !== undefined && val !== null) {
        form.append(key, String(val));
      }
    });
    return coreRequest<T>(path, {
      ...options,
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded', ...(options?.headers || {}) },
      body: form.toString(),
    });
  },

  postMultipart<T>(path: string, formData: FormData, options?: RequestOptions): Promise<T> {
    return coreRequest<T>(path, {
      ...options,
      method: 'POST',
      body: formData,
    });
  },
};

export function resolveMediaUrl(raw?: string | null): string | null {
  const trimmed = raw?.trim();
  if (!trimmed) return null;

  const marker = '/floating_flavors_api/';
  const markerIdx = trimmed.lastIndexOf(marker);
  if (markerIdx >= 0) {
    let rel = trimmed.slice(markerIdx + marker.length).replace(/^\/+/, '');
    while (rel.startsWith('floating_flavors_api/')) {
      rel = rel.slice('floating_flavors_api/'.length).replace(/^\/+/, '');
    }
    return `${API_BASE_URL}/${rel}`;
  }

  if (trimmed.startsWith('floating_flavors_api/')) {
    let rel = trimmed;
    while (rel.startsWith('floating_flavors_api/')) {
      rel = rel.slice('floating_flavors_api/'.length).replace(/^\/+/, '');
    }
    return `${API_BASE_URL}/${rel}`;
  }

  if (/^https?:\/\//i.test(trimmed)) {
    if (trimmed.includes('yourdomain.com/')) {
      const rel = trimmed.split('yourdomain.com/')[1] ?? '';
      return `${API_BASE_URL}/${rel.replace(/^\/+/, '')}`;
    }
    if (trimmed.includes('://localhost') || trimmed.includes('://127.0.0.1')) {
      const idx = trimmed.indexOf('/', trimmed.indexOf('://') + 3);
      const path = idx >= 0 ? trimmed.slice(idx + 1) : '';
      return `${API_BASE_URL}/${path.replace(/^\/+/, '')}`;
    }
    return trimmed;
  }

  return `${API_BASE_URL}/${trimmed.replace(/^\/+/, '')}`;
}

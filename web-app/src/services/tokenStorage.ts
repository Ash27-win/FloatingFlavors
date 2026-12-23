import type { AuthUser, UserRole } from '../types';

const KEYS = {
  ACCESS_TOKEN: 'ff_access_token',
  REFRESH_TOKEN: 'ff_refresh_token',
  USER_ID: 'ff_user_id',
  ROLE: 'ff_user_role',
  NAME: 'ff_user_name',
  EMAIL: 'ff_user_email',
  LOYALTY: 'ff_loyalty_points',
  REMEMBER_ME: 'ff_remember_me',
} as const;

export const tokenStorage = {
  saveTokens(accessToken: string, refreshToken: string): void {
    localStorage.setItem(KEYS.ACCESS_TOKEN, accessToken);
    localStorage.setItem(KEYS.REFRESH_TOKEN, refreshToken);
  },

  getAccessToken(): string | null {
    return localStorage.getItem(KEYS.ACCESS_TOKEN);
  },

  getRefreshToken(): string | null {
    return localStorage.getItem(KEYS.REFRESH_TOKEN);
  },

  saveUser(user: AuthUser): void {
    localStorage.setItem(KEYS.USER_ID, String(user.id));
    localStorage.setItem(KEYS.ROLE, user.role);
    localStorage.setItem(KEYS.NAME, user.name);
    localStorage.setItem(KEYS.EMAIL, user.email);
    localStorage.setItem(KEYS.LOYALTY, String(user.loyalty_points ?? 0));
  },

  getUser(): AuthUser | null {
    const id = Number(localStorage.getItem(KEYS.USER_ID) || 0);
    const role = localStorage.getItem(KEYS.ROLE) as UserRole | null;
    const token = localStorage.getItem(KEYS.ACCESS_TOKEN);
    if (!id || !role || !token) return null;
    return {
      id,
      role,
      name: localStorage.getItem(KEYS.NAME) || `${role} User`,
      email: localStorage.getItem(KEYS.EMAIL) || '',
      loyalty_points: Number(localStorage.getItem(KEYS.LOYALTY) || 0),
    };
  },

  saveRememberMe(remember: boolean): void {
    localStorage.setItem(KEYS.REMEMBER_ME, remember ? '1' : '0');
  },

  getRememberMe(): boolean {
    const val = localStorage.getItem(KEYS.REMEMBER_ME);
    return val === null ? true : val === '1';
  },

  clearAll(): void {
    Object.values(KEYS).forEach((k) => localStorage.removeItem(k));
  },
};

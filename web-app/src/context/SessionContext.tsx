import React, { createContext, useContext, useEffect, useState } from 'react';
import { authApi } from '../services/authApi';
import { tokenStorage } from '../services/tokenStorage';
import type { AuthUser, UserRole } from '../types';

interface SessionContextValue {
  user: AuthUser | null;
  isAuthenticated: boolean;
  loginWithCredentials: (
    email: string,
    password: string,
    role: UserRole,
    rememberMe: boolean
  ) => Promise<AuthUser>;
  loginMock: (role: UserRole, email?: string) => void;
  logout: () => Promise<void>;
}

const SessionContext = createContext<SessionContextValue | undefined>(undefined);

const DEFAULT_USERS: Record<UserRole, AuthUser> = {
  User: { id: 1, name: 'Rohan Verma', email: 'rohan@floatingflavors.com', role: 'User', loyalty_points: 240 },
  Admin: { id: 10, name: 'Kitchen Admin', email: 'admin@floatingflavors.com', role: 'Admin', loyalty_points: 0 },
  Delivery: { id: 4, name: 'Vikram Singh', email: 'vikram@floatingflavors.com', role: 'Delivery', loyalty_points: 0 },
};

export const SessionProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<AuthUser | null>(() => {
    if (!tokenStorage.getRememberMe()) {
      tokenStorage.clearAll();
      return null;
    }
    return tokenStorage.getUser();
  });

  useEffect(() => {
    const onExpired = () => setUser(null);
    window.addEventListener('ff:auth-expired', onExpired);
    return () => window.removeEventListener('ff:auth-expired', onExpired);
  }, []);

  const loginWithCredentials = async (
    email: string,
    password: string,
    role: UserRole,
    rememberMe: boolean
  ): Promise<AuthUser> => {
    const resp = await authApi.login(email, password, role);
    if (!resp.success || !resp.data) {
      throw new Error(resp.message || 'Login failed');
    }
    const { user: loggedUser, access_token, refresh_token } = resp.data;
    tokenStorage.saveTokens(access_token, refresh_token);
    tokenStorage.saveUser(loggedUser);
    tokenStorage.saveRememberMe(rememberMe);
    setUser(loggedUser);
    return loggedUser;
  };

  const loginMock = (role: UserRole, email?: string) => {
    const base = DEFAULT_USERS[role];
    const next = email ? { ...base, email } : base;
    tokenStorage.saveUser(next);
    setUser(next);
  };

  const logout = async () => {
    const current = user;
    try {
      if (current?.role === 'Admin') {
        await authApi.adminLogout();
      } else if (current?.id) {
        await authApi.userLogout(current.id);
      }
    } catch {
      // ignore network error on logout; always clear local session
    } finally {
      tokenStorage.clearAll();
      setUser(null);
    }
  };

  return (
    <SessionContext.Provider
      value={{
        user,
        isAuthenticated: Boolean(user),
        loginWithCredentials,
        loginMock,
        logout,
      }}
    >
      {children}
    </SessionContext.Provider>
  );
};

export function useSession(): SessionContextValue {
  const ctx = useContext(SessionContext);
  if (!ctx) throw new Error('useSession must be used within SessionProvider');
  return ctx;
}

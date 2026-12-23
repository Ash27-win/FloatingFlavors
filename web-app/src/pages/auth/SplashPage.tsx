import React, { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { UtensilsCrossed } from 'lucide-react';
import { authApi } from '../../services/authApi';
import { tokenStorage } from '../../services/tokenStorage';

export const SplashPage: React.FC = () => {
  const navigate = useNavigate();

  useEffect(() => {
    let active = true;

    const verifyAndRoute = async () => {
      await new Promise((r) => setTimeout(r, 700));
      if (!active) return;

      const rememberMe = tokenStorage.getRememberMe();
      const accessToken = tokenStorage.getAccessToken();
      const savedUser = tokenStorage.getUser();

      if (!rememberMe || !accessToken || !savedUser) {
        if (!rememberMe) tokenStorage.clearAll();
        navigate('/onboarding', { replace: true });
        return;
      }

      if (savedUser.role === 'Admin') {
        navigate('/admin/dashboard', { replace: true });
        return;
      }
      if (savedUser.role === 'Delivery') {
        navigate('/delivery/dashboard', { replace: true });
        return;
      }

      try {
        const res = await authApi.verifyUserHome(savedUser.id);
        if (!active) return;
        if (res.status === 'success' && res.data?.userStats) {
          navigate('/user/home', { replace: true });
        } else {
          tokenStorage.clearAll();
          navigate('/login', { replace: true });
        }
      } catch {
        if (!active) return;
        navigate('/login', { replace: true });
      }
    };

    verifyAndRoute();
    return () => {
      active = false;
    };
  }, [navigate]);

  return (
    <div className="min-h-screen bg-linear-to-br from-brand-orange to-brand-orange-dark text-white flex flex-col items-center justify-center p-6">
      <div className="w-20 h-20 rounded-3xl bg-white/20 backdrop-blur flex items-center justify-center shadow-lg mb-5 animate-pulse">
        <UtensilsCrossed className="w-10 h-10 text-white" />
      </div>
      <h1 className="text-3xl font-bold tracking-tight">Floating Flavors</h1>
      <p className="mt-2 text-sm text-white/85">Crafted fresh. Delivered live.</p>
      <div className="mt-8 w-8 h-8 rounded-full border-2 border-white/40 border-t-white animate-spin" />
    </div>
  );
};

import React from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Bell,
  Bike,
  Bot,
  CalendarCheck,
  ClipboardList,
  Home,
  LayoutDashboard,
  LogOut,
  Settings,
  User,
  Users,
  UtensilsCrossed,
} from 'lucide-react';
import { useSession } from '../context/SessionContext';
import type { UserRole } from '../types';

interface NavItem {
  label: string;
  to: string;
  icon: React.ComponentType<{ className?: string }>;
}

const ROLE_CONFIG: Record<
  UserRole,
  {
    title: string;
    accentBg: string;
    accentText: string;
    accentSoft: string;
    notificationsTo: string;
    chatTo?: string;
    navItems: NavItem[];
  }
> = {
  User: {
    title: 'Floating Flavors',
    accentBg: 'bg-brand-orange',
    accentText: 'text-brand-orange',
    accentSoft: 'bg-brand-orange-soft text-brand-orange',
    notificationsTo: '/user/notifications',
    chatTo: '/user/chat',
    navItems: [
      { label: 'Home', to: '/user/home', icon: Home },
      { label: 'Menu', to: '/user/menu', icon: UtensilsCrossed },
      { label: 'Booking', to: '/user/booking', icon: CalendarCheck },
      { label: 'Orders', to: '/user/orders', icon: ClipboardList },
      { label: 'Settings', to: '/user/settings', icon: Settings },
    ],
  },
  Admin: {
    title: 'Admin Console',
    accentBg: 'bg-brand-orange',
    accentText: 'text-brand-orange',
    accentSoft: 'bg-brand-orange-soft text-brand-orange',
    notificationsTo: '/admin/notifications',
    navItems: [
      { label: 'Dashboard', to: '/admin/dashboard', icon: LayoutDashboard },
      { label: 'Orders', to: '/admin/orders', icon: ClipboardList },
      { label: 'Menu', to: '/admin/menu', icon: UtensilsCrossed },
      { label: 'Users', to: '/admin/users', icon: Users },
      { label: 'Profile', to: '/admin/profile', icon: User },
    ],
  },
  Delivery: {
    title: 'Delivery Partner',
    accentBg: 'bg-accent-teal',
    accentText: 'text-accent-teal',
    accentSoft: 'bg-teal-50 text-accent-teal',
    notificationsTo: '/delivery/notifications',
    chatTo: '/delivery/chat',
    navItems: [
      { label: 'Orders', to: '/delivery/dashboard', icon: Bike },
      { label: 'Profile', to: '/delivery/profile', icon: User },
    ],
  },
};

export const RoleShell: React.FC<{ role: UserRole }> = ({ role }) => {
  const config = ROLE_CONFIG[role];
  const { user, logout } = useSession();
  const navigate = useNavigate();

  React.useEffect(() => {
    if (!user) {
      navigate('/login', { replace: true });
    } else if (user.role !== role) {
      if (user.role === 'Admin') navigate('/admin/dashboard', { replace: true });
      else if (user.role === 'Delivery') navigate('/delivery/dashboard', { replace: true });
      else navigate('/user/home', { replace: true });
    }
  }, [user, role, navigate]);

  const handleLogout = async () => {
    await logout();
    navigate('/login', { replace: true });
  };

  if (!user || user.role !== role) {
    return null;
  }

  return (
    <div className="min-h-screen flex flex-col md:flex-row bg-surface-bg text-ink-primary">
      {/* Desktop Sidebar */}
      <aside className="hidden md:flex md:w-64 md:flex-col md:fixed md:inset-y-0 bg-surface-card border-r border-gray-200 z-30">
        <div className="h-16 px-5 flex items-center gap-3 border-b border-gray-100">
          <img src="/app-icon.png" alt="Floating Flavors" className="w-9 h-9 rounded-xl object-cover shadow-sm shrink-0 bg-white" />
          <div className="min-w-0">
            <p className="text-sm font-bold truncate">{config.title}</p>
            <p className="text-xs text-ink-muted truncate">{role} Portal</p>
          </div>
        </div>

        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {config.navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                    isActive ? config.accentSoft : 'text-ink-secondary hover:bg-gray-100'
                  }`
                }
              >
                <Icon className="w-4 h-4 shrink-0" />
                <span>{item.label}</span>
              </NavLink>
            );
          })}

          {config.chatTo && (
            <NavLink
              to={config.chatTo}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                  isActive ? config.accentSoft : 'text-ink-secondary hover:bg-gray-100'
                }`
              }
            >
              <Bot className="w-4 h-4 shrink-0" />
              <span>AI Assistant</span>
            </NavLink>
          )}
        </nav>

        {/* User Footer */}
        <div className="p-3 border-t border-gray-100">
          <div className="flex items-center justify-between px-2">
            <div className="min-w-0">
              <p className="text-sm font-semibold truncate">{user?.name ?? `${role} User`}</p>
              <p className="text-xs text-ink-muted truncate">{user?.email}</p>
            </div>
            <button
              type="button"
              onClick={() => void handleLogout()}
              title="Sign Out"
              className="p-2 rounded-lg text-ink-muted hover:text-red-600 hover:bg-red-50 transition-colors cursor-pointer"
            >
              <LogOut className="w-4 h-4" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 md:pl-64 flex flex-col min-h-screen">
        {/* Top Bar */}
        <header className="sticky top-0 z-20 h-16 bg-surface-card/95 backdrop-blur border-b border-gray-200 px-4 md:px-6 flex items-center justify-between">
          <div className="flex items-center gap-2.5 md:hidden">
            <img src="/app-icon.png" alt="Floating Flavors" className="w-8 h-8 rounded-lg object-cover shrink-0 bg-white" />
            <span className="font-bold text-base">{config.title}</span>
          </div>

          <div className="hidden md:block">
            <span className="text-xs font-semibold uppercase tracking-wider px-2.5 py-1 rounded-full bg-gray-100 text-ink-secondary">
              {role} Workspace
            </span>
          </div>

          <div className="flex items-center gap-2">
            {config.chatTo && (
              <button
                type="button"
                onClick={() => navigate(config.chatTo!)}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl bg-gray-100 hover:bg-gray-200 text-xs font-semibold text-ink-primary transition-colors cursor-pointer"
              >
                <Bot className={`w-4 h-4 ${config.accentText}`} />
                <span className="hidden sm:inline">AI Chat</span>
              </button>
            )}
            <button
              type="button"
              onClick={() => navigate(config.notificationsTo)}
              aria-label="Notifications"
              className="relative p-2 rounded-xl hover:bg-gray-100 text-ink-secondary transition-colors cursor-pointer"
            >
              <Bell className="w-5 h-5" />
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-brand-orange" />
            </button>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 p-4 md:p-6 pb-24 md:pb-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 bg-surface-card border-t border-gray-200 z-30 px-2 py-1.5 flex items-center justify-around">
        {config.navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex flex-col items-center gap-0.5 px-3 py-1 rounded-xl text-[11px] font-medium transition-colors ${
                  isActive ? config.accentText : 'text-ink-muted'
                }`
              }
            >
              <Icon className="w-5 h-5" />
              <span>{item.label}</span>
            </NavLink>
          );
        })}
      </nav>
    </div>
  );
};

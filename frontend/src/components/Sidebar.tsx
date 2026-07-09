import React from 'react';
import { NavLink } from 'react-router-dom';
import { useDispatch, useSelector } from 'react-redux';
import type { RootState } from '../store';
import { logout } from '../features/authSlice';
import { ThemeToggle } from './ThemeToggle';
import { LayoutDashboard, MessageSquareText, Search, LogOut } from 'lucide-react';

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard', end: true },
  { to: '/log', icon: MessageSquareText, label: 'Log Interaction', end: false },
  { to: '/search', icon: Search, label: 'Search', end: false },
];

export const Sidebar: React.FC = () => {
  const dispatch = useDispatch();
  const user = useSelector((s: RootState) => s.auth.user);

  return (
    <aside className="w-64 border-r border-slate-200/60 dark:border-slate-800/60 bg-white/70 dark:bg-dark-900/70 backdrop-blur-md flex flex-col h-screen p-4 justify-between transition-colors duration-200 shrink-0">
      <div className="space-y-6">
        {/* Brand */}
        <div className="flex items-center space-x-3 px-2">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-600 to-indigo-600 flex items-center justify-center text-white font-bold shadow-md shadow-blue-500/20">
            M
          </div>
          <div>
            <h1 className="font-bold text-slate-800 dark:text-white leading-none">MedIntel</h1>
            <span className="text-[11px] text-indigo-500 font-semibold tracking-wider uppercase">AI CRM</span>
          </div>
        </div>

        {/* Navigation */}
        <nav className="space-y-1">
          {navItems.map(({ to, icon: Icon, label, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `w-full flex items-center space-x-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 shadow-sm'
                    : 'text-slate-600 dark:text-slate-400 hover:bg-slate-100/50 dark:hover:bg-slate-800/50'
                }`
              }
            >
              <Icon className="w-4 h-4" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      {/* Bottom: user + theme + logout */}
      <div className="space-y-3 pt-4 border-t border-slate-200/60 dark:border-slate-800/60">
        <div className="flex items-center justify-between px-2">
          <div className="flex items-center space-x-2 min-w-0">
            <div className="w-8 h-8 rounded-full bg-indigo-100 dark:bg-indigo-950/60 flex items-center justify-center text-indigo-600 dark:text-indigo-400 font-semibold text-xs shrink-0">
              {user?.username.slice(0, 2).toUpperCase()}
            </div>
            <div className="truncate">
              <p className="text-xs font-semibold text-slate-800 dark:text-white leading-none truncate">{user?.username}</p>
              <span className="text-[10px] text-slate-500 truncate block">{user?.email}</span>
            </div>
          </div>
          <ThemeToggle />
        </div>

        <button
          onClick={() => dispatch(logout())}
          className="w-full flex items-center space-x-3 px-3 py-2.5 rounded-xl text-sm font-medium text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/30 transition-all"
        >
          <LogOut className="w-4 h-4" />
          <span>Logout</span>
        </button>
      </div>
    </aside>
  );
};

export default Sidebar;

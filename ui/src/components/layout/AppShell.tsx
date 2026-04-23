import type { ReactNode } from 'react';
import { NavLink } from 'react-router-dom';
import { LayoutDashboard, Settings, PlayCircle, ExternalLink } from 'lucide-react';
import { clsx, type ClassValue } from 'clsx';
import { twMerge } from 'tailwind-merge';

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const navItems = [
    { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { to: '/settings', icon: Settings, label: 'Settings' },
  ];

  return (
    <div className="flex min-h-screen bg-neutral-bg1">
      {/* Sidebar */}
      <aside className="glass-panel w-64 fixed inset-y-0 left-0 hidden md:flex flex-col z-20">
        <div className="p-6 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-brand flex items-center justify-center shadow-glow">
            <PlayCircle className="text-white w-6 h-6" />
          </div>
          <span className="font-bold text-lg tracking-tight">TubeTrend</span>
        </div>

        <nav className="flex-1 px-4 py-4 space-y-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                cn(
                  'flex items-center gap-3 px-4 py-3 rounded-lg transition-all duration-200 group',
                  isActive
                    ? 'bg-brand/10 text-brand font-medium'
                    : 'text-text-secondary hover:bg-white/5 hover:text-text-primary'
                )
              }
            >
              <item.icon className="w-5 h-5" />
              <span>{item.label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-4 mt-auto border-t border-white/5">
          <a
            href="https://github.com"
            target="_blank"
            rel="noreferrer"
            className="flex items-center justify-between px-4 py-3 rounded-lg text-text-muted hover:text-text-secondary hover:bg-white/5 transition-all text-sm"
          >
            <span>Documentation</span>
            <ExternalLink className="w-4 h-4" />
          </a>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 md:ml-64 min-h-screen flex flex-col relative">
        {/* Top Header Placeholder for Mobile */}
        <header className="md:hidden glass-panel h-16 flex items-center px-6 sticky top-0 z-30">
           <div className="flex items-center gap-3">
            <PlayCircle className="text-brand w-6 h-6" />
            <span className="font-bold text-lg tracking-tight">TubeTrend</span>
          </div>
        </header>

        {children}
      </main>
    </div>
  );
}

import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const navItems = [
  { to: '/resumes', label: 'Resumes' },
];

export default function SideRail() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate('/login');
  }

  return (
    <aside className="flex h-screen w-60 flex-col justify-between border-r border-line/10 bg-inkraised px-5 py-6">
      <div>
        <div className="mb-10 flex items-start justify-between">
          <div>
            <p className="font-display text-lg font-semibold tracking-tight text-paper">Resume<span className="text-signal">.</span>Analyzer</p>
            <p className="mt-0.5 font-mono text-[11px] uppercase tracking-wider text-paper/40">Interview Assistant</p>
          </div>

          <button
            onClick={toggleTheme}
            title={theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode'}
            aria-label="Toggle color theme"
            className="mt-0.5 flex h-7 w-7 shrink-0 items-center justify-center rounded-md border border-line/10 text-paper/50 transition-colors hover:border-signal/40 hover:text-signal"
          >
            {theme === 'dark' ? (
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="4" />
                <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" />
              </svg>
            ) : (
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M21 12.79A9 9 0 1111.21 3 7 7 0 0021 12.79z" />
              </svg>
            )}
          </button>
        </div>

        <nav className="flex flex-col gap-1">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `rounded-md px-3 py-2 text-sm transition-colors ${
                  isActive
                    ? 'bg-signal/10 text-signal'
                    : 'text-paper/60 hover:bg-line/5 hover:text-paper'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="border-t border-line/10 pt-4">
        <p className="truncate text-sm text-paper/80">{user?.name}</p>
        <p className="truncate font-mono text-xs text-paper/40">{user?.email}</p>
        <button
          onClick={handleLogout}
          className="mt-3 w-full rounded-md border border-line/10 px-3 py-1.5 text-left text-sm text-paper/60 transition-colors hover:border-danger/40 hover:text-danger"
        >
          Sign out
        </button>
      </div>
    </aside>
  );
}

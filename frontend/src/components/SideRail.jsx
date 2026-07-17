import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const navItems = [
  { to: '/resumes', label: 'Resumes' },
];

export default function SideRail() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate('/login');
  }

  return (
    <aside className="flex h-screen w-60 flex-col justify-between border-r border-white/10 bg-inkraised px-5 py-6">
      <div>
        <div className="mb-10">
          <p className="font-display text-lg font-semibold tracking-tight text-paper">Resume<span className="text-signal">.</span>Analyzer</p>
          <p className="mt-0.5 font-mono text-[11px] uppercase tracking-wider text-paper/40">Interview Assistant</p>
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
                    : 'text-paper/60 hover:bg-white/5 hover:text-paper'
                }`
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="border-t border-white/10 pt-4">
        <p className="truncate text-sm text-paper/80">{user?.name}</p>
        <p className="truncate font-mono text-xs text-paper/40">{user?.email}</p>
        <button
          onClick={handleLogout}
          className="mt-3 w-full rounded-md border border-white/10 px-3 py-1.5 text-left text-sm text-paper/60 transition-colors hover:border-danger/40 hover:text-danger"
        >
          Sign out
        </button>
      </div>
    </aside>
  );
}

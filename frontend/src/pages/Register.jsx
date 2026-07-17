import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { authApi } from '../api/endpoints';
import { useAuth } from '../context/AuthContext';

export default function Register() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const { login } = useAuth();
  const navigate = useNavigate();

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');

    if (password.length < 6) {
      setError('Password must be at least 6 characters.');
      return;
    }

    setSubmitting(true);
    try {
      const { data } = await authApi.register({ name, email, password });
      login(data.token, data.user);
      navigate('/resumes');
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not create your account.');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-ink px-4">
      <div className="w-full max-w-sm">
        <div className="mb-8 text-center">
          <p className="font-display text-2xl font-semibold text-paper">
            Resume<span className="text-signal">.</span>Analyzer
          </p>
          <p className="mt-1 text-sm text-paper/50">Create an account to get started.</p>
        </div>

        <form onSubmit={handleSubmit} className="rounded-xl border border-white/10 bg-inkraised p-6">
          {error && (
            <p className="mb-4 rounded-md border border-danger/30 bg-danger/10 px-3 py-2 text-sm text-danger">
              {error}
            </p>
          )}

          <label className="mb-1 block text-xs uppercase tracking-wider text-paper/40">Name</label>
          <input
            type="text"
            required
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="mb-4 w-full rounded-md border border-white/10 bg-ink px-3 py-2 text-sm text-paper outline-none focus:border-signal"
            placeholder="Jane Doe"
          />

          <label className="mb-1 block text-xs uppercase tracking-wider text-paper/40">Email</label>
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mb-4 w-full rounded-md border border-white/10 bg-ink px-3 py-2 text-sm text-paper outline-none focus:border-signal"
            placeholder="you@example.com"
          />

          <label className="mb-1 block text-xs uppercase tracking-wider text-paper/40">Password</label>
          <input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mb-6 w-full rounded-md border border-white/10 bg-ink px-3 py-2 text-sm text-paper outline-none focus:border-signal"
            placeholder="At least 6 characters"
          />

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-md bg-signal py-2 text-sm font-medium text-ink transition-opacity hover:opacity-90 disabled:opacity-50"
          >
            {submitting ? 'Creating account…' : 'Create account'}
          </button>
        </form>

        <p className="mt-4 text-center text-sm text-paper/50">
          Already have an account?{' '}
          <Link to="/login" className="text-signal hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  );
}

import { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import SideRail from '../components/SideRail';
import { resumeApi } from '../api/endpoints';

const statusStyles = {
  uploaded: 'text-paper/40',
  parsed: 'text-signal',
  analyzed: 'text-signal',
  failed: 'text-danger',
};

export default function Resumes() {
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState('');
  const fileInputRef = useRef(null);
  const navigate = useNavigate();

  async function loadResumes() {
    try {
      const { data } = await resumeApi.list();
      setResumes(data.resumes);
    } catch (err) {
      setError('Could not load your resumes.');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadResumes();
  }, []);

  async function handleFileSelect(e) {
    const file = e.target.files?.[0];
    if (!file) return;

    if (file.type !== 'application/pdf') {
      setError('Only PDF files are accepted.');
      return;
    }

    setError('');
    setUploading(true);
    try {
      await resumeApi.upload(file);
      await loadResumes();
    } catch (err) {
      setError(err.response?.data?.detail || 'Upload failed.');
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  }

  async function handleDelete(id, e) {
    e.stopPropagation();
    if (!confirm('Delete this resume and all its analysis?')) return;
    await resumeApi.remove(id);
    await loadResumes();
  }

  return (
    <div className="flex min-h-screen bg-ink">
      <SideRail />

      <main className="flex-1 px-10 py-8">
        <div className="mb-8 flex items-center justify-between">
          <div>
            <h1 className="font-display text-2xl font-semibold text-paper">Your resumes</h1>
            <p className="mt-1 text-sm text-paper/50">Upload a resume to get AI analysis and interview prep.</p>
          </div>

          <label className="cursor-pointer rounded-md bg-signal px-4 py-2 text-sm font-medium text-oncolor transition-opacity hover:opacity-90">
            {uploading ? 'Uploading…' : '+ Upload resume'}
            <input
              ref={fileInputRef}
              type="file"
              accept="application/pdf"
              onChange={handleFileSelect}
              disabled={uploading}
              className="hidden"
            />
          </label>
        </div>

        {error && (
          <p className="mb-6 rounded-md border border-danger/30 bg-danger/10 px-3 py-2 text-sm text-danger">
            {error}
          </p>
        )}

        {loading ? (
          <p className="font-mono text-sm text-paper/40">Loading…</p>
        ) : resumes.length === 0 ? (
          <div className="rounded-xl border border-dashed border-line/15 px-6 py-16 text-center">
            <p className="text-paper/60">No resumes yet.</p>
            <p className="mt-1 text-sm text-paper/40">Upload a PDF to get started — analysis takes a few seconds.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {resumes.map((resume) => (
              <button
                key={resume.id}
                onClick={() => navigate(`/resumes/${resume.id}`)}
                className="group relative rounded-xl border border-line/10 bg-inkraised p-4 text-left transition-colors hover:border-signal/40"
              >
                <p className="truncate pr-6 font-medium text-paper">{resume.originalFileName}</p>
                <p className={`mt-1 font-mono text-xs uppercase tracking-wider ${statusStyles[resume.status] || 'text-paper/40'}`}>
                  {resume.status}
                </p>
                <p className="mt-3 text-xs text-paper/30">
                  {new Date(resume.createdAt).toLocaleDateString()}
                </p>
                <span
                  onClick={(e) => handleDelete(resume.id, e)}
                  className="absolute right-3 top-3 text-paper/20 opacity-0 transition-opacity hover:text-danger group-hover:opacity-100"
                  title="Delete"
                >
                  ✕
                </span>
              </button>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

/**
 * A radial gauge for the resume score (0-100). This is the page's
 * signature element: the arc fill genuinely encodes the score rather
 * than decorating it, and the color shifts from amber (needs work)
 * to signal-cyan (strong) so the reading is legible at a glance.
 */
export default function ScoreGauge({ score = 0, size = 160 }) {
  const strokeWidth = 10;
  const radius = (size - strokeWidth) / 2;
  const circumference = 2 * Math.PI * radius;
  const clamped = Math.max(0, Math.min(100, score));
  const offset = circumference - (clamped / 100) * circumference;

  const color =
    clamped >= 70
      ? 'rgb(var(--c-signal))'
      : clamped >= 40
      ? 'rgb(var(--c-gap))'
      : 'rgb(var(--c-danger))';

  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="rgb(var(--c-line) / 0.08)"
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 0.6s ease' }}
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center">
        <span className="font-mono text-3xl font-semibold text-paper">{clamped}</span>
        <span className="font-mono text-[10px] uppercase tracking-wider text-paper/40">/ 100</span>
      </div>
    </div>
  );
}

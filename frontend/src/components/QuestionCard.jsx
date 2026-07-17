import { useState } from 'react';

const difficultyStyles = {
  Easy: 'bg-signal/10 text-signal border-signal/30',
  Medium: 'bg-gap/10 text-gap border-gap/30',
  Hard: 'bg-danger/10 text-danger border-danger/30',
};

export default function QuestionCard({ question }) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="rounded-lg border border-white/10 bg-inkraised p-4">
      <div className="flex items-start justify-between gap-3">
        <p className="font-body text-sm text-paper">{question.question}</p>
        <span
          className={`shrink-0 rounded border px-2 py-0.5 font-mono text-[10px] uppercase tracking-wider ${
            difficultyStyles[question.difficulty] || difficultyStyles.Medium
          }`}
        >
          {question.difficulty}
        </span>
      </div>

      <button
        onClick={() => setExpanded(!expanded)}
        className="mt-3 font-mono text-xs uppercase tracking-wider text-paper/40 hover:text-signal"
      >
        {expanded ? '− Hide hint' : '+ Show hint / model answer'}
      </button>

      {expanded && (
        <p className="mt-2 border-t border-white/10 pt-2 text-sm text-paper/70">
          {question.modelAnswerOrHint || question.model_answer_or_hint}
        </p>
      )}
    </div>
  );
}

export function SkillChip({ label, present }) {
  return (
    <span className={present ? 'skill-chip-present' : 'skill-chip-missing'}>
      {present ? '●' : '○'} {label}
    </span>
  );
}

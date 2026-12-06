// Small logo mark: one loop that opens out into a line.
export default function LoopMark({ className = "h-7 w-7" }) {
  return (
    <svg viewBox="0 0 32 24" className={className} fill="none" aria-hidden="true">
      <defs>
        <linearGradient id="mark-gradient" x1="0" x2="1">
          <stop offset="0" stopColor="#6B5CE7" />
          <stop offset="0.6" stopColor="#1FA89A" />
          <stop offset="1" stopColor="#F4B740" />
        </linearGradient>
      </defs>
      <path
        d="M3 17C3 5 17 4 17 12C17 19 8 18 9 12C10 6 20 8 29 10"
        stroke="url(#mark-gradient)"
        strokeWidth="2.4"
        strokeLinecap="round"
      />
    </svg>
  );
}

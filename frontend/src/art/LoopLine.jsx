import { LOOP_PATH, LOOP_VIEWBOX } from "./loopPath.js";

const reduced =
  typeof window !== "undefined" &&
  window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

// The line that starts as a knot of loops and settles into a calm line.
// It draws itself once, then a dot travels along it.
export default function LoopLine({ className = "", strokeWidth = 2.6 }) {
  return (
    <svg
      viewBox={LOOP_VIEWBOX}
      preserveAspectRatio="xMidYMid slice"
      className={className}
      role="img"
      aria-label="A line that starts as a tangle of loops and settles into a calm line"
    >
      <defs>
        <linearGradient id="loop-gradient" x1="0" x2="1" y1="0" y2="0">
          <stop offset="0" stopColor="#6B5CE7" />
          <stop offset="0.55" stopColor="#1FA89A" />
          <stop offset="1" stopColor="#F4B740" />
        </linearGradient>
      </defs>
      <path
        d={LOOP_PATH}
        pathLength="1"
        className="loop-draw"
        fill="none"
        stroke="url(#loop-gradient)"
        strokeWidth={strokeWidth}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {!reduced && (
        <circle r="7" fill="#0E2A3B" stroke="#EDF1F5" strokeWidth="3" opacity="0">
          <animateMotion dur="14s" begin="5.2s" repeatCount="indefinite" path={LOOP_PATH} />
          <animate
            attributeName="opacity"
            values="0;1;1;0"
            keyTimes="0;0.04;0.94;1"
            dur="14s"
            begin="5.2s"
            repeatCount="indefinite"
          />
        </circle>
      )}
    </svg>
  );
}

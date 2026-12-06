import LoopLine from "../../art/LoopLine.jsx";

const TRUST = ["A research prototype", "Not a diagnosis", "Stop at any time"];

function Check() {
  return (
    <svg viewBox="0 0 16 16" className="h-4 w-4 text-lagoon-deep" fill="none" aria-hidden="true">
      <path d="M3 8.5l3.2 3L13 4.5" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export default function Hero({ onStart }) {
  return (
    <section id="top" className="relative flex min-h-[100svh] flex-col overflow-hidden bg-fog">
      <div className="mx-auto w-full max-w-6xl px-6 pt-32 lg:pt-36">
        <h1
          className="rise font-display text-[clamp(2.6rem,6vw,5.2rem)] leading-[1.03] tracking-tight text-ink"
          style={{ animationDelay: "0.1s" }}
        >
          <span className="block">Your mind runs in loops.</span>
          <span className="block">Let&rsquo;s trace them.</span>
        </h1>

        <p
          className="rise mt-6 max-w-xl text-lg leading-relaxed text-mist"
          style={{ animationDelay: "0.35s" }}
        >
          A short, adaptive conversation about how you worry, replay and react.
          You get a summary that shows what was heard, how clearly, and what is
          still unknown.
        </p>

        <div
          className="rise mt-8 flex flex-wrap items-center gap-x-6 gap-y-4"
          style={{ animationDelay: "0.55s" }}
        >
          <button
            type="button"
            onClick={onStart}
            className="rounded-full bg-marigold px-8 py-4 text-base font-semibold text-ink shadow-[0_10px_30px_-10px_rgba(244,183,64,0.9)] transition hover:-translate-y-0.5 hover:shadow-[0_16px_34px_-10px_rgba(244,183,64,1)]"
          >
            Start the conversation
          </button>
          <a href="#how" className="text-base font-medium text-ink underline decoration-iris decoration-2 underline-offset-4">
            See how it works
          </a>
        </div>

        <ul
          className="rise mt-8 flex flex-wrap gap-x-6 gap-y-2 text-sm text-mist"
          style={{ animationDelay: "0.75s" }}
        >
          {TRUST.map((item) => (
            <li key={item} className="flex items-center gap-2">
              <Check />
              {item}
            </li>
          ))}
        </ul>
      </div>

      <div
        className="relative mt-6 min-h-[240px] flex-1"
        style={{
          WebkitMaskImage: "linear-gradient(to bottom, transparent, black 16%, black 84%, transparent)",
          maskImage: "linear-gradient(to bottom, transparent, black 16%, black 84%, transparent)",
        }}
      >
        <LoopLine className="absolute inset-0 h-full w-full" />
      </div>
    </section>
  );
}

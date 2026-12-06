import { useEffect, useState } from "react";

import LoopMark from "../art/LoopMark.jsx";

const STATUS = {
  scored: { label: "Scored", style: "bg-iris/10 text-iris" },
  insufficient_evidence: { label: "Not enough evidence", style: "bg-marigold/25 text-amber-900" },
  no_concern_reported: { label: "No concern reported", style: "bg-lagoon/15 text-lagoon-deep" },
  not_assessed: { label: "Not assessed", style: "bg-ink/5 text-mist" },
};

const RATING = {
  present: { label: "Indicator present", style: "bg-iris/10 text-iris" },
  absent: { label: "Indicator absent", style: "bg-lagoon/15 text-lagoon-deep" },
  not_rated: { label: "Not rated", style: "bg-ink/5 text-mist" },
};

const humanise = (name) => name.replace(/_/g, " ");

// Show true/false as yes/no, and put quote marks around the person's own words.
const showValue = (value) =>
  value === true ? "yes" : value === false ? "no" : `"${String(value)}"`;

const BANDS = [
  { key: "few", label: "Few" },
  { key: "some", label: "Some" },
  { key: "many", label: "Many" },
];

const CONFIDENCE = {
  limited: "Limited evidence",
  moderate: "Moderate evidence",
  fair: "Fair amount of evidence",
};

// Three steps instead of a 0-100 number: the evidence shows which indicators
// were reported, not how strong they are.
function BandMeter({ band, shown }) {
  const activeIndex = BANDS.findIndex((item) => item.key === band);

  return (
    <div className="w-full shrink-0 sm:w-56">
      <div className="flex gap-1.5" role="img" aria-label={`${band} indicators reported`}>
        {BANDS.map((item, index) => (
          <div key={item.key} className="flex-1">
            <div
              className={`h-3 rounded-full transition-all duration-700 ${
                shown && index <= activeIndex
                  ? "bg-gradient-to-r from-iris to-lagoon"
                  : "bg-ink/10"
              }`}
              style={{ transitionDelay: `${index * 250}ms` }}
            />
            <p
              className={`mt-2 text-center text-xs ${
                index === activeIndex ? "font-semibold text-ink" : "text-mist"
              }`}
            >
              {item.label}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}

function TopicRow({ item, shown }) {
  const status = STATUS[item.status] || STATUS.not_assessed;
  const hasDetail =
    item.indicators.length > 0 || item.details.length > 0 || item.unknown_attributes.length > 0;

  return (
    <li className="py-5">
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-display text-xl text-ink">{item.label}</h3>
        <span className={`shrink-0 rounded-full px-3 py-1 text-xs font-semibold ${status.style}`}>
          {status.label}
        </span>
      </div>

      {item.level !== null && (
        <div
          className="mt-3 h-2 w-full rounded-full bg-ink/5"
          role="img"
          aria-label={`${Math.round(item.level * 100)} percent of rated indicators were present`}
        >
          <div
            className="h-2 rounded-full bg-gradient-to-r from-iris via-lagoon to-marigold"
            style={{
              width: shown ? `${Math.round(item.level * 100)}%` : "0%",
              transition: "width 1.4s cubic-bezier(0.3, 0.7, 0.2, 1)",
            }}
          />
        </div>
      )}

      {item.note && <p className="mt-2 text-sm text-mist">{item.note}</p>}

      {hasDetail && (
        <details className="mt-3 text-sm">
          <summary className="cursor-pointer font-medium text-iris">Show the evidence</summary>

          {item.indicators.length > 0 && (
            <ul className="mt-3 space-y-2">
              {item.indicators.map((indicator) => (
                <li key={indicator.attribute} className="flex flex-wrap items-center gap-2">
                  <span className="font-semibold capitalize text-ink">
                    {humanise(indicator.attribute)}:
                  </span>
                  <span className="text-mist">{showValue(indicator.value)}</span>
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs ${
                      (RATING[indicator.rating] || RATING.not_rated).style
                    }`}
                  >
                    {(RATING[indicator.rating] || RATING.not_rated).label}
                  </span>
                  {indicator.turn != null && (
                    <span className="text-xs text-mist/70">answer {indicator.turn}</span>
                  )}
                </li>
              ))}
            </ul>
          )}

          {item.details.length > 0 && (
            <p className="mt-3 text-mist">
              <span className="font-semibold text-ink">Context, not scored: </span>
              {item.details
                .map((detail) => `${humanise(detail.attribute)}: ${detail.value}`)
                .join("; ")}
            </p>
          )}

          {item.unknown_attributes.length > 0 && (
            <p className="mt-2 text-mist">
              <span className="font-semibold text-ink">Still unknown: </span>
              {item.unknown_attributes.map(humanise).join(", ")}
            </p>
          )}
        </details>
      )}
    </li>
  );
}

function MlCard({ model }) {
  if (!model || model.neurotic_probability == null) return null;

  return (
    <section className="mt-8 rounded-3xl border border-ink/10 bg-white p-6 text-sm">
      <h2 className="font-display text-xl text-ink">Separate model prediction</h2>
      <p className="mt-2 text-mist">
        This comes from a different machine learning model. It is not part of the
        behavioural score above.
      </p>
      <p className="mt-3 text-ink">
        Model output: {Math.round(model.neurotic_probability * 100)}% probability for the
        "neurotic" class, from {model.words} words of your messages.
      </p>
      <p className="mt-2 text-mist">
        Treat this with care. The model reads only the text you typed, and a short
        conversation gives it very little to work with. It can disagree with the
        behavioural summary above, and neither is a diagnosis.
      </p>
    </section>
  );
}

function Shell({ children }) {
  return (
    <div className="mx-auto max-w-3xl px-4 py-10 sm:py-16">
      <div className="mb-8 flex items-center gap-2.5">
        <LoopMark />
        <span className="font-display text-lg text-ink">Neuroticism Assessment</span>
      </div>
      {children}
    </div>
  );
}

export default function Result({ data, safetyMessage, onRestart }) {
  const [shown, setShown] = useState(false);

  // Start the bar and ring animations just after the page appears.
  useEffect(() => {
    const timer = setTimeout(() => setShown(true), 150);
    return () => clearTimeout(timer);
  }, []);

  if (data.safety_pause) {
    return (
      <Shell>
        <div className="rounded-3xl bg-white p-8 shadow-sm">
          <h1 className="font-display text-3xl text-ink">We paused the conversation</h1>
          <p className="mt-4 text-lg text-ink">
            {safetyMessage ||
              "We paused because of what you shared. No score has been produced."}
          </p>
          <p className="mt-4 text-mist">
            If you are in distress or at risk of harm, please contact a trusted
            person, a health professional, or your local emergency or crisis
            service.
          </p>
          <button
            type="button"
            onClick={onRestart}
            className="mt-7 rounded-full border border-ink/20 px-6 py-3 font-medium text-ink hover:bg-ink/5"
          >
            Back to the start
          </button>
        </div>
      </Shell>
    );
  }

  const result = data.result;
  const overall = result.overall;

  return (
    <Shell>
      <h1 className="font-display text-4xl text-ink md:text-5xl">Your summary</h1>
      <p className="mt-2 text-sm font-medium text-amber-900">{result.title}</p>

      <section className="mt-8 flex flex-col items-start gap-6 rounded-3xl bg-white p-7 shadow-[0_30px_60px_-35px_rgba(14,42,59,0.35)] sm:flex-row sm:items-center">
        {overall.band ? (
          <BandMeter band={overall.band} shown={shown} />
        ) : (
          <div className="flex h-24 w-full shrink-0 items-center justify-center rounded-2xl border-2 border-dashed border-ink/20 p-5 text-center text-sm text-mist sm:w-56">
            No overall result
          </div>
        )}
        <div>
          <h2 className="font-display text-2xl text-ink">
            {overall.band
              ? `${overall.band[0].toUpperCase()}${overall.band.slice(1)} indicators reported`
              : "Not enough evidence yet"}
          </h2>
          <p className="mt-2 text-mist">{overall.note}</p>
          <p className="mt-3 text-sm text-ink">
            {overall.constructs_scored} of {overall.constructs_total} topics scored.{" "}
            {overall.constructs_with_evidence} had some evidence.
          </p>
          <p className="mt-3">
            <span className="rounded-full bg-marigold/25 px-3 py-1 text-xs font-semibold text-amber-900">
              {CONFIDENCE[overall.confidence] || CONFIDENCE.limited}
            </span>
          </p>
          <p className="mt-2 text-xs text-mist">
            This shows how many of the rated indicators were reported, not how strong
            they are. It is not a score out of 100.
          </p>
        </div>
      </section>

      <section className="mt-10">
        <h2 className="font-display text-2xl text-ink">Breakdown by topic</h2>
        <ul className="mt-2 divide-y divide-ink/10 border-y border-ink/10">
          {result.constructs.map((item) => (
            <TopicRow key={item.construct} item={item} shown={shown} />
          ))}
        </ul>
      </section>

      <MlCard model={result.ml_prediction} />

      <section className="mt-10 border-l-2 border-marigold pl-5 text-sm text-ink">
        <h2 className="font-display text-xl">Limitations</h2>
        <ul className="mt-3 list-disc space-y-1.5 pl-5 text-mist">
          {result.limitations.map((line) => (
            <li key={line}>{line}</li>
          ))}
        </ul>
      </section>

      <button
        type="button"
        onClick={onRestart}
        className="mt-10 rounded-full bg-marigold px-8 py-4 font-semibold text-ink transition hover:-translate-y-0.5"
      >
        Start a new conversation
      </button>
    </Shell>
  );
}

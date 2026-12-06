const PRINCIPLES = [
  [
    "Grounded in research notes",
    "Each follow-up question is guided by a curated knowledge base about worry, rumination, stress and self-evaluation. The assistant is not allowed to invent science.",
  ],
  [
    "Missing is not low",
    "If something was not discussed it is marked unknown. It is never counted as a low score.",
  ],
  [
    "No diagnosis",
    "The result is an experimental summary of the conversation, with its limits written next to it.",
  ],
];

const SAMPLE = [
  ["Worry", "Scored", "4 of 4 rated indicators present", 100],
  ["Emotional reactivity", "Not enough evidence", "Only 1 indicator could be rated", null],
  ["Rumination", "Not assessed", "Not discussed. This is not a low score.", null],
];

export default function Honest() {
  return (
    <section className="bg-ink py-24 text-white lg:py-32">
      <div className="mx-auto grid max-w-6xl gap-16 px-6 lg:grid-cols-2">
        <div>
          <h2 className="font-display text-4xl leading-tight md:text-5xl">
            A summary that shows its work
          </h2>
          <div className="mt-10 space-y-8">
            {PRINCIPLES.map(([title, text]) => (
              <div key={title} className="border-l-2 border-marigold pl-5">
                <h3 className="font-display text-xl">{title}</h3>
                <p className="mt-2 max-w-md text-white/70">{text}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="self-center rounded-3xl border border-white/15 bg-white/[0.06] p-7">
          <p className="text-sm text-white/60">Example summary, made-up sample data</p>
          <ul className="mt-5 divide-y divide-white/10">
            {SAMPLE.map(([name, status, note, level]) => (
              <li key={name} className="py-4">
                <div className="flex items-center justify-between gap-3">
                  <span className="font-display text-lg">{name}</span>
                  <span className="rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-white/80">
                    {status}
                  </span>
                </div>
                {level !== null && (
                  <div className="mt-3 h-1.5 w-full rounded-full bg-white/10">
                    <div
                      className="h-1.5 rounded-full bg-gradient-to-r from-iris via-lagoon to-marigold"
                      style={{ width: `${level}%` }}
                    />
                  </div>
                )}
                <p className="mt-2 text-sm text-white/60">{note}</p>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

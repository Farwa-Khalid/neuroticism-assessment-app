import { useState } from "react";

const PATTERNS = [
  {
    name: "Worry",
    text: "Thinking ahead about things that might go wrong. The assistant looks at how often it happens and how hard it is to put aside.",
    asks: ["What the worry is about", "Whether it keeps returning", "How often", "How long it lasts", "How hard it is to control"],
  },
  {
    name: "Rumination",
    text: "Replaying past events or feelings again and again, looking for causes and meaning without moving forward.",
    asks: ["What gets replayed", "How often", "How long it lasts", "How hard it is to stop"],
  },
  {
    name: "Emotional reactivity",
    text: "How quickly and strongly feelings rise after something sets them off, and how long they take to settle.",
    asks: ["What sets it off", "How strong it gets", "How long it lasts", "How quickly you recover", "Whether it affects daily life"],
  },
  {
    name: "Sensitivity to social evaluation",
    text: "Expecting to be judged or criticised, and how much that stings when it happens.",
    asks: ["Expecting negative judgement", "Sensitivity to criticism", "How long the feeling stays", "Whether you avoid situations"],
  },
  {
    name: "Stress vulnerability",
    text: "How easily everyday pressure feels like too much, and how long it takes to come back from it.",
    asks: ["What triggers stress", "How long it lasts", "How quickly you recover", "Whether it affects daily life"],
  },
  {
    name: "Negative self-evaluation",
    text: "Harsh self-criticism, self-doubt and the feeling of not being good enough.",
    asks: ["Self-doubt", "Self-criticism", "Feeling inadequate", "How long and how controllable", "Effect on daily life"],
  },
  {
    name: "Repetitive negative thinking",
    text: "Negative thoughts that come back, are hard to switch off and get in the way of daily life.",
    asks: ["Whether thoughts repeat", "How long they last", "How hard it is to switch off", "Effect on daily life"],
  },
];

export default function Patterns() {
  const [active, setActive] = useState(0);
  const current = PATTERNS[active];

  return (
    <section id="patterns" className="scroll-mt-20 bg-fog py-24 lg:py-32">
      <div className="mx-auto max-w-6xl px-6">
        <h2 className="max-w-2xl font-display text-4xl leading-tight text-ink md:text-5xl">
          Seven patterns the conversation listens for
        </h2>
        <p className="mt-5 max-w-xl text-lg text-mist">
          You do not have to cover all of them. The assistant follows what you
          bring up and leaves the rest as unknown.
        </p>

        <div className="mt-14 grid gap-10 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.3fr)]">
          <div role="tablist" aria-label="Patterns" className="flex flex-col">
            {PATTERNS.map((pattern, index) => (
              <button
                key={pattern.name}
                role="tab"
                id={`pattern-tab-${index}`}
                aria-selected={index === active}
                aria-controls="pattern-panel"
                type="button"
                onClick={() => setActive(index)}
                className={`border-l-[3px] py-3.5 pl-5 text-left font-display text-xl transition-all ${
                  index === active
                    ? "border-iris pl-7 text-ink"
                    : "border-ink/10 text-mist hover:border-iris/50 hover:text-ink"
                }`}
              >
                {pattern.name}
              </button>
            ))}
          </div>

          <div
            key={active}
            id="pattern-panel"
            role="tabpanel"
            aria-labelledby={`pattern-tab-${active}`}
            className="pop rounded-3xl bg-white p-8 shadow-[0_30px_60px_-30px_rgba(14,42,59,0.25)] md:p-10"
          >
            <h3 className="font-display text-3xl text-ink">{current.name}</h3>
            <p className="mt-4 text-lg leading-relaxed text-mist">{current.text}</p>
            <p className="mt-8 font-semibold text-ink">What the assistant may ask about</p>
            <ul className="mt-3 space-y-2.5">
              {current.asks.map((item) => (
                <li key={item} className="flex items-start gap-3 text-mist">
                  <span className="mt-2 h-2 w-2 shrink-0 rounded-full bg-gradient-to-br from-iris to-lagoon" />
                  {item}
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </section>
  );
}

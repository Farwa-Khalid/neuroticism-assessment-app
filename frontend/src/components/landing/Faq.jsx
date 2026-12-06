import { useState } from "react";

const QUESTIONS = [
  [
    "Is this a diagnosis?",
    "No. This is a research prototype. The summary describes only what came up in this one conversation, and it should not be used for medical or personal decisions.",
  ],
  [
    "How long does it take?",
    "It depends on your answers. Most people spend a few minutes, and you can finish at any time.",
  ],
  [
    "Why does it ask follow-up questions?",
    "Because it adapts. Each question is chosen from what you have already said and what is still unknown, so no two conversations are the same.",
  ],
  [
    "What if I feel upset while answering?",
    "Stop whenever you like. If the assistant notices signs of serious distress it pauses and shows a supportive message instead of a score. If you are struggling, please talk to someone you trust or a health professional.",
  ],
  [
    "Who built this?",
    "It is a university final year project that studies how an assistant can ask careful questions about neuroticism without guessing.",
  ],
];

export default function Faq() {
  const [open, setOpen] = useState(0);

  return (
    <section id="faq" className="scroll-mt-20 bg-white py-24 lg:py-32">
      <div className="mx-auto grid max-w-6xl gap-12 px-6 lg:grid-cols-[1fr_1.6fr]">
        <h2 className="font-display text-4xl leading-tight text-ink md:text-5xl">
          Questions you may have
        </h2>

        <div className="divide-y divide-ink/10 border-y border-ink/10">
          {QUESTIONS.map(([question, answer], index) => {
            const isOpen = open === index;
            return (
              <div key={question}>
                <button
                  type="button"
                  aria-expanded={isOpen}
                  onClick={() => setOpen(isOpen ? -1 : index)}
                  className="flex w-full items-center justify-between gap-6 py-5 text-left"
                >
                  <span className="font-display text-xl text-ink">{question}</span>
                  <span
                    aria-hidden="true"
                    className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-ink/20 text-lg text-ink transition-transform duration-300 ${
                      isOpen ? "rotate-45 bg-marigold" : ""
                    }`}
                  >
                    +
                  </span>
                </button>
                <div
                  className={`grid transition-[grid-template-rows] duration-300 ease-out ${
                    isOpen ? "grid-rows-[1fr]" : "grid-rows-[0fr]"
                  }`}
                >
                  <div className="overflow-hidden">
                    <p className="max-w-xl pb-5 text-mist">{answer}</p>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

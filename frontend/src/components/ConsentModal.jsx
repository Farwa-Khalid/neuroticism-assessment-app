import { useEffect, useState } from "react";

const AGREEMENTS = [
  "I understand this is a research prototype. It does not give a diagnosis or medical advice.",
  "I am 18 or older.",
  "I understand my answers are sent to Google's Gemini AI service to be understood, and are deleted when the session ends. I will not type names or contact details.",
];

export default function ConsentModal({ onAgree, onClose, starting, error }) {
  const [checked, setChecked] = useState(AGREEMENTS.map(() => false));
  const allChecked = checked.every(Boolean);

  useEffect(() => {
    const onKey = (event) => {
      if (event.key === "Escape" && !starting) onClose();
    };
    document.addEventListener("keydown", onKey);
    const previous = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.removeEventListener("keydown", onKey);
      document.body.style.overflow = previous;
    };
  }, [onClose, starting]);

  const toggle = (index) =>
    setChecked((old) => old.map((value, i) => (i === index ? !value : value)));

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto bg-ink/60 p-4 backdrop-blur-sm"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !starting) onClose();
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="consent-title"
        className="pop my-auto w-full max-w-lg rounded-3xl bg-white p-8 shadow-2xl"
      >
        <h2 id="consent-title" className="font-display text-3xl text-ink">
          Before we talk
        </h2>
        <p className="mt-3 text-mist">
          Please read and tick each line. You can leave at any time, and you can
          finish the conversation whenever you like.
        </p>

        <div className="mt-6 space-y-3">
          {AGREEMENTS.map((text, index) => (
            <label
              key={text}
              className={`flex cursor-pointer items-start gap-3 rounded-2xl border p-4 text-sm transition ${
                checked[index] ? "border-iris bg-iris/5" : "border-ink/15 hover:border-ink/30"
              }`}
            >
              <input
                type="checkbox"
                className="mt-0.5 h-5 w-5 shrink-0 accent-iris"
                checked={checked[index]}
                onChange={() => toggle(index)}
                autoFocus={index === 0}
              />
              <span className="text-ink">{text}</span>
            </label>
          ))}
        </div>

        {error && (
          <p role="alert" className="mt-4 text-sm text-red-700">
            {error}
          </p>
        )}

        <div className="mt-7 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
          <button
            type="button"
            onClick={onClose}
            disabled={starting}
            className="rounded-full px-6 py-3 font-medium text-ink hover:bg-ink/5 disabled:opacity-50"
          >
            Not now
          </button>
          <button
            type="button"
            onClick={onAgree}
            disabled={!allChecked || starting}
            className="rounded-full bg-marigold px-7 py-3 font-semibold text-ink transition enabled:hover:-translate-y-0.5 disabled:cursor-not-allowed disabled:bg-ink/10 disabled:text-ink/40"
          >
            {starting ? "Starting..." : "Agree and start"}
          </button>
        </div>
      </div>
    </div>
  );
}

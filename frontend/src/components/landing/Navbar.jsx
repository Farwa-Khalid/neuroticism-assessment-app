import { useEffect, useState } from "react";

import LoopMark from "../../art/LoopMark.jsx";

const LINKS = [
  ["About", "#about"],
  ["Patterns", "#patterns"],
  ["How it works", "#how"],
  ["Privacy", "#privacy"],
  ["Questions", "#faq"],
];

export default function Navbar({ onStart }) {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <header
      className={`fixed inset-x-0 top-0 z-40 transition-all duration-300 ${
        scrolled ? "border-b border-ink/10 bg-fog/85 py-3 backdrop-blur" : "py-5"
      }`}
    >
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6">
        <a href="#top" className="flex items-center gap-2.5">
          <LoopMark />
          <span className="font-display text-lg text-ink">Neuroticism Assessment</span>
        </a>

        <nav className="hidden items-center gap-8 md:flex" aria-label="Main">
          {LINKS.map(([label, href]) => (
            <a key={href} href={href} className="text-sm text-mist transition hover:text-ink">
              {label}
            </a>
          ))}
        </nav>

        <button
          type="button"
          onClick={onStart}
          className="rounded-full bg-ink px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-iris"
        >
          Start
        </button>
      </div>
    </header>
  );
}

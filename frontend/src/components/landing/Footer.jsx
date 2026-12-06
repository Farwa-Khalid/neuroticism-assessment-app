import LoopMark from "../../art/LoopMark.jsx";

export default function Footer() {
  return (
    <footer className="bg-ink py-12 text-white/70">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-6 md:flex-row md:items-start md:justify-between">
        <div className="max-w-md">
          <div className="flex items-center gap-2.5 text-white">
            <LoopMark />
            <span className="font-display text-lg">Neuroticism Assessment</span>
          </div>
          <p className="mt-3 text-sm">
            A research prototype made for a final year project. It is not a
            medical device and does not give a diagnosis. If you are in
            distress, please contact a health professional or your local
            emergency service.
          </p>
        </div>
        <nav className="flex gap-6 text-sm" aria-label="Footer">
          <a href="#about" className="hover:text-white">About</a>
          <a href="#privacy" className="hover:text-white">Privacy</a>
          <a href="#faq" className="hover:text-white">Questions</a>
        </nav>
      </div>
    </footer>
  );
}

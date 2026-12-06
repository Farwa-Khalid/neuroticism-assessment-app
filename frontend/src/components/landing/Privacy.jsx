const icon = "h-6 w-6 text-iris";

const POINTS = [
  {
    title: "Kept only while you chat",
    text: "Your answers are held in the server's memory for this session. They are deleted when you finish, or after an hour of silence. There is no account and no database.",
    svg: (
      <svg viewBox="0 0 24 24" className={icon} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 7v5l3 2" />
      </svg>
    ),
  },
  {
    title: "Understood by an AI service",
    text: "Each answer is sent to Google's Gemini AI service so that it can be understood. Please do not type names, addresses or contact details.",
    svg: (
      <svg viewBox="0 0 24 24" className={icon} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M4 5h16v11H9l-5 4z" />
      </svg>
    ),
  },
  {
    title: "Your call, all the way",
    text: "You choose to start, you choose what to share, and you can finish whenever you like.",
    svg: (
      <svg viewBox="0 0 24 24" className={icon} fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z" />
        <path d="M9 12l2 2 4-4" />
      </svg>
    ),
  },
];

export default function Privacy() {
  return (
    <section id="privacy" className="scroll-mt-20 bg-fog py-24 lg:py-32">
      <div className="mx-auto max-w-6xl px-6">
        <h2 className="max-w-2xl font-display text-4xl leading-tight text-ink md:text-5xl">
          Your answers stay in the session
        </h2>
        <div className="mt-14 grid gap-10 md:grid-cols-3">
          {POINTS.map((point) => (
            <div key={point.title}>
              {point.svg}
              <h3 className="mt-4 font-display text-xl text-ink">{point.title}</h3>
              <p className="mt-2 text-mist">{point.text}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

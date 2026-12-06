import useInView from "../../hooks/useInView.js";

const STEPS = [
  ["Agree", "You read a short agreement and choose to continue."],
  ["Talk", "You answer in your own words. Each question follows what you just said, not a fixed script."],
  ["Stop when you like", "Finish at any point. You do not need to answer everything."],
  ["Read the summary", "See what was heard, how clearly, and what is still unknown."],
];

export default function Journey() {
  const [ref, seen] = useInView(0.35);

  return (
    <section id="how" className="scroll-mt-20 bg-white py-24 lg:py-32">
      <div className="mx-auto max-w-6xl px-6">
        <h2 className="max-w-2xl font-display text-4xl leading-tight text-ink md:text-5xl">
          How a conversation works
        </h2>

        <div ref={ref} className="relative mt-16">
          <div
            aria-hidden="true"
            className={`absolute left-[12.5%] right-[12.5%] top-5 hidden h-0.5 origin-left bg-gradient-to-r from-iris via-lagoon to-marigold transition-transform duration-[1800ms] ease-out lg:block ${
              seen ? "scale-x-100" : "scale-x-0"
            }`}
          />
          <ol className="grid gap-10 lg:grid-cols-4 lg:gap-6">
            {STEPS.map(([title, text], index) => (
              <li key={title} className="relative lg:text-center">
                <span className="relative z-10 flex h-10 w-10 items-center justify-center rounded-full bg-ink font-display text-lg text-white lg:mx-auto">
                  {index + 1}
                </span>
                <h3 className="mt-5 font-display text-2xl text-ink">{title}</h3>
                <p className="mt-2 text-mist lg:mx-auto lg:max-w-[16rem]">{text}</p>
              </li>
            ))}
          </ol>
        </div>
      </div>
    </section>
  );
}

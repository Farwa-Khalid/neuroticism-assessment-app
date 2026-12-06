import useInView from "../../hooks/useInView.js";

export default function FinalCta({ onStart }) {
  const [ref, seen] = useInView(0.4);

  return (
    <section ref={ref} className="bg-fog py-24 lg:py-32">
      <div className="mx-auto max-w-6xl px-6">
        <div className="relative">
          <div
            aria-hidden="true"
            className={`h-0.5 origin-left bg-gradient-to-r from-iris via-lagoon to-marigold transition-transform duration-[2200ms] ease-out ${
              seen ? "scale-x-100" : "scale-x-0"
            }`}
          />
          <span
            aria-hidden="true"
            className={`absolute -top-[7px] right-0 h-4 w-4 rounded-full bg-ink transition-opacity delay-[2000ms] duration-500 ${
              seen ? "opacity-100" : "opacity-0"
            }`}
          />
        </div>

        <h2 className="mt-14 max-w-4xl font-display text-4xl leading-tight text-ink md:text-6xl">
          Start when you are ready.
        </h2>
        <p className="mt-5 max-w-lg text-lg text-mist">
          It takes a few minutes, and you can stop at any point.
        </p>
        <button
          type="button"
          onClick={onStart}
          className="mt-8 rounded-full bg-marigold px-8 py-4 text-base font-semibold text-ink shadow-[0_10px_30px_-10px_rgba(244,183,64,0.9)] transition hover:-translate-y-0.5"
        >
          Start the conversation
        </button>
      </div>
    </section>
  );
}

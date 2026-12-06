export default function About() {
  return (
    <section id="about" className="scroll-mt-20 bg-white py-24 lg:py-32">
      <div className="mx-auto grid max-w-6xl gap-16 px-6 lg:grid-cols-2 lg:items-center">
        <div>
          <h2 className="font-display text-4xl leading-tight text-ink md:text-5xl">
            What neuroticism means
          </h2>
          <p className="mt-6 max-w-lg text-lg leading-relaxed text-mist">
            Neuroticism is one of the five broad personality traits that
            psychologists use. It describes how strongly a person tends to feel
            negative emotions such as worry, tension or low mood, and how easily
            everyday pressure sets them off.
          </p>
          <p className="mt-4 max-w-lg text-lg leading-relaxed text-mist">
            Everyone feels these things sometimes. The trait is about how often,
            how intensely and for how long. It is a spectrum, and a higher level
            is not an illness.
          </p>
        </div>

        <figure>
          <div className="relative pt-10">
            <div
              className="drift absolute top-0 -translate-x-1/2 text-center"
              style={{ left: "50%" }}
            >
              <p className="whitespace-nowrap text-sm font-medium text-ink">You, somewhere here</p>
              <span className="mx-auto mt-1 block h-4 w-4 rounded-full border-[3px] border-ink bg-white" />
            </div>
            <div className="h-3 w-full rounded-full bg-gradient-to-r from-lagoon via-iris to-marigold" />
          </div>
          <div className="mt-3 flex justify-between text-sm text-mist">
            <span>Reacts less to stress</span>
            <span>Reacts more to stress</span>
          </div>
          <figcaption className="mt-8 max-w-sm border-l-2 border-iris pl-4 text-mist">
            A personality trait, not a disorder or a diagnosis. Everyone sits
            somewhere on this line, and it can shift over time.
          </figcaption>
        </figure>
      </div>
    </section>
  );
}

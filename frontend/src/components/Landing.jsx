import About from "./landing/About.jsx";
import Faq from "./landing/Faq.jsx";
import FinalCta from "./landing/FinalCta.jsx";
import Footer from "./landing/Footer.jsx";
import Hero from "./landing/Hero.jsx";
import Honest from "./landing/Honest.jsx";
import Journey from "./landing/Journey.jsx";
import Navbar from "./landing/Navbar.jsx";
import Patterns from "./landing/Patterns.jsx";
import Privacy from "./landing/Privacy.jsx";

export default function Landing({ onStart }) {
  return (
    <>
      <Navbar onStart={onStart} />
      <Hero onStart={onStart} />
      <About />
      <Patterns />
      <Journey />
      <Honest />
      <Privacy />
      <Faq />
      <FinalCta onStart={onStart} />
      <Footer />
    </>
  );
}

(function () {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
  const artwork = document.querySelector(".hero-art");

  if (artwork) {
    artwork.addEventListener("pointermove", function (event) {
      if (reducedMotion.matches || event.pointerType === "touch") return;

      const bounds = artwork.getBoundingClientRect();
      const x = (event.clientX - bounds.left) / bounds.width - 0.5;
      const y = (event.clientY - bounds.top) / bounds.height - 0.5;
      artwork.style.setProperty("--scene-x", (x * 30).toFixed(2) + "px");
      artwork.style.setProperty("--scene-y", (y * 24).toFixed(2) + "px");
      artwork.style.setProperty("--scene-tilt-x", (-y * 18).toFixed(2) + "deg");
      artwork.style.setProperty("--scene-tilt-y", (x * 22).toFixed(2) + "deg");
    }, { passive: true });

    artwork.addEventListener("pointerleave", function () {
      for (const property of ["--scene-x", "--scene-y", "--scene-tilt-x", "--scene-tilt-y"]) {
        artwork.style.removeProperty(property);
      }
    });
  }

  if (reducedMotion.matches || !("IntersectionObserver" in window)) return;

  const observer = new IntersectionObserver(function (entries) {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      entry.target.classList.add("motion-enter");
      observer.unobserve(entry.target);
    }
  });

  const sections = document.querySelectorAll(".hero-copy, .feature, .page-heading, .stat-card, .panel, .form-card");
  sections.forEach(function (section) { observer.observe(section); });
})();

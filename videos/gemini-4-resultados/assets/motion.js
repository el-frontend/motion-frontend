window.mountGeminiScene = (id, animate) => {
  const mount = document.getElementById(`slot-${id}`);
  const find = (selector) => mount.querySelector(selector);
  const timeline = gsap.timeline({ paused: true });

  const reveal = (selector, at, duration = 0.4) => {
    timeline.fromTo(find(selector), { opacity: 0, y: 36 }, {
      opacity: 1, y: 0, duration, ease: "expo.out",
    }, at);
  };

  const grow = (selector, at, duration = 0.8) => {
    timeline.fromTo(find(selector), { scaleX: 0 }, {
      scaleX: 1, duration, ease: "power2.inOut",
    }, at);
  };

  animate({ timeline, find, beat: window.geminiBeats[id], reveal, grow });
  window.__timelines[id] = timeline;
};

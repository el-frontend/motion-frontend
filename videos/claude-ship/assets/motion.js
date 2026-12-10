window.mountClaudeShipScene = (id, animate) => {
  const mount = document.getElementById(`slot-${id}`);
  const find = (selector) => mount.querySelector(selector);
  const timeline = gsap.timeline({ paused: true });
  const beat = window.claudeShipBeats[id];

  const reveal = (selector, at, { x = 0, y = 28, duration = 0.34 } = {}) => {
    timeline.fromTo(find(selector), { opacity: 0, x, y }, {
      opacity: 1, x: 0, y: 0, duration, ease: "power3.out",
    }, at);
  };

  const draw = (selector, at, axis = "scaleX", duration = 0.26) => {
    timeline.fromTo(find(selector), { [axis]: 0 }, {
      [axis]: 1, duration, ease: "power2.inOut",
    }, at);
  };

  animate({ timeline, find, beat, reveal, draw });
  window.__timelines[id] = timeline;
};

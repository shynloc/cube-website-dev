{
  const teamPanel = panels.get('team');
  const liquid = teamPanel.querySelector('.liquid-film');
  function syncLiquid() {
    if (active.id !== 'team' || document.hidden || reduced.matches || document.getElementById('arrival')) {
      liquid.pause();
      return;
    }
    if (!liquid.hasAttribute('src')) liquid.src = liquid.dataset.src;
    // The poster is the first frame and also covers browsers that restrict autoplay.
    liquid.play().catch(() => {});
  }
  document.addEventListener('visibilitychange', syncLiquid);
  reduced.addEventListener('change', syncLiquid);
  window.addEventListener('lifang-arrived', syncLiquid);
  window.addEventListener('lifang-face', syncLiquid);
  window.addEventListener('pageshow', syncLiquid);
  syncLiquid();

  let hovered = null;
  let pointerX = 0, pointerY = 0, frame = 0;

  function placeReflection() {
    frame = 0;
    if (!hovered || reduced.matches) return;
    // Measure the stationary list item. Measuring the tilted surface feeds its
    // movement back into the pointer coordinates, especially at the card edge.
    const rect = hovered.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const axis = (point, start, span) => Math.max(-1, Math.min(1, 2 * (point - start) / span - 1));
    hovered.style.setProperty('--foil-u', axis(pointerX, rect.left, rect.width).toFixed(4));
    hovered.style.setProperty('--foil-v', axis(pointerY, rect.top, rect.height).toFixed(4));
  }
  function queueReflection() {
    if (hovered && !frame && !reduced.matches) frame = requestAnimationFrame(placeReflection);
  }
  function releaseCard() {
    if (!hovered) return;
    hovered.classList.remove('is-lit');
    hovered = null;
    cancelAnimationFrame(frame);
    frame = 0;
  }

  for (const card of teamPanel.querySelectorAll('.roster-card')) {
    function follow(event) {
      if (event.pointerType !== 'mouse' && event.pointerType !== 'pen') return;
      pointerX = event.clientX;
      pointerY = event.clientY;
      if (hovered === card) {
        queueReflection();
        return;
      }
      releaseCard();
      hovered = card;
      placeReflection();
      card.classList.add('is-lit');
    }
    card.addEventListener('pointerenter', follow);
    card.addEventListener('pointermove', follow);
    for (const type of ['pointerleave','pointercancel']) {
      card.addEventListener(type, () => { if (hovered === card) releaseCard(); });
    }
  }
  teamPanel.addEventListener('scroll', queueReflection, {passive:true});
  window.addEventListener('resize', queueReflection);
  window.addEventListener('blur', releaseCard);
  window.addEventListener('lifang-face', () => { if (teamPanel.inert) releaseCard(); });
}

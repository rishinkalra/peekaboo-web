// The house on the home page: tap a window to open it, sparkles wherever you tap.
(function () {
  const hero = document.querySelector('.pb-hero');
  if (!hero) return;
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const wins = [...document.querySelectorAll('.pb-win')];
  function toggle(w, open) {
    const o = open === undefined ? !w.classList.contains('open') : open;
    w.classList.toggle('open', o);
    w.setAttribute('aria-pressed', o);
  }
  wins.forEach(w => w.addEventListener('click', () => { w.dataset.touched = 1; toggle(w); }));
  // one hint on load: Grandma peeks out, then hides again
  if (!reduce && wins[0]) {
    setTimeout(() => toggle(wins[0], true), 1300);
    setTimeout(() => { if (!wins[0].dataset.touched) toggle(wins[0], false); }, 3900);
  }
  const cols = ['#ffd84d', '#ef7a63', '#7fb6f5', '#8fd19e', '#b9a2f0'];
  hero.addEventListener('pointerdown', ev => {
    if (reduce || ev.target.closest('a')) return;
    for (let i = 0; i < 9; i++) {
      const s = document.createElement('span');
      s.className = 'pb-spark';
      s.textContent = i % 3 ? '✦' : '★';
      s.style.left = ev.clientX + 'px';
      s.style.top = ev.clientY + 'px';
      s.style.color = cols[i % cols.length];
      document.body.appendChild(s);
      const a = Math.random() * Math.PI * 2, d = 40 + Math.random() * 60;
      s.animate([
        { transform: 'translate(-50%,-50%) scale(1)', opacity: 1 },
        { transform: `translate(calc(-50% + ${Math.cos(a) * d}px),calc(-50% + ${Math.sin(a) * d}px)) scale(0.3) rotate(${(Math.random() - .5) * 180}deg)`, opacity: 0 }
      ], { duration: 700 + Math.random() * 300, easing: 'cubic-bezier(.2,.7,.3,1)' }).onfinish = () => s.remove();
    }
  });
})();

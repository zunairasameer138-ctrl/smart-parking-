// Landing page: live lot status + scroll reveal + hero background video motion preference + CTA hover effect.
fetch('/api/dashboard').then(r => r.json()).then(d => {
  const s = d.summary;
  document.getElementById('liveTxt').textContent = `${s.available} of ${s.total} spaces free right now`;
}).catch(() => document.getElementById('liveTxt').textContent = 'Lot status unavailable');

const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && e.target.classList.add('in')), { threshold: .15 });
document.querySelectorAll('.reveal').forEach(el => io.observe(el));

const heroVideo = document.getElementById('heroBg');
if (heroVideo) {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const startVideo = () => {
    if (reducedMotion.matches || heroVideo.dataset.loadRequested) return;
    heroVideo.dataset.loadRequested = 'true';
    heroVideo.preload = 'auto';
    heroVideo.load();
    heroVideo.play().catch(() => {});
  };
  const deferVideo = () => {
    if (reducedMotion.matches) return;
    if ('requestIdleCallback' in window) window.requestIdleCallback(startVideo, { timeout: 2000 });
    else window.setTimeout(startVideo, 1000);
  };
  if (document.readyState === 'complete') deferVideo();
  else window.addEventListener('load', deferVideo, { once: true });
  reducedMotion.addEventListener('change', event => {
    if (event.matches) heroVideo.pause();
    else startVideo();
  });
}

const ctaTitle = document.getElementById('ctaTitle');
if (ctaTitle) {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const randomColor = () => `hsl(${Math.floor(Math.random() * 360)} 92% 64%)`;
  const lines = ctaTitle.innerHTML.split(/<br\s*\/?>/i);

  ctaTitle.textContent = '';
  lines.forEach((line, lineIdx) => {
    if (lineIdx > 0) ctaTitle.appendChild(document.createElement('br'));
    const words = line.trim().split(/\s+/);
    words.forEach((word, wordIdx) => {
      if (wordIdx > 0) ctaTitle.appendChild(document.createTextNode(' '));
      const wordEl = document.createElement('span');
      wordEl.className = 'cta-word';
      wordEl.setAttribute('aria-hidden', 'true');

      const chars = [...word].map((ch, chIdx) => {
        const chEl = document.createElement('span');
        chEl.className = 'cta-ch';
        chEl.textContent = ch;
        chEl.style.transitionDelay = `${chIdx * 18}ms`;
        wordEl.appendChild(chEl);
        return chEl;
      });

      wordEl.addEventListener('mouseenter', () => {
        const color = randomColor();
        const dir = Math.random() < 0.5 ? -1 : 1;
        wordEl.style.color = color;
        if (!reducedMotion.matches) {
          wordEl.style.transform = `translate(${dir * (3 + Math.random() * 4)}px, ${-(4 + Math.random() * 4)}px) rotate(${dir * (1 + Math.random() * 1.5)}deg)`;
          chars.forEach((chEl, i) => {
            const wave = Math.sin(i * 0.9) * 3;
            chEl.style.transform = `translateY(${-2 + wave}px)`;
          });
        }
      });

      wordEl.addEventListener('mousemove', e => {
        if (reducedMotion.matches) return;
        const rect = wordEl.getBoundingClientRect();
        const dx = ((e.clientX - rect.left) / rect.width - 0.5) * 8;
        const dy = ((e.clientY - rect.top) / rect.height - 0.5) * 8 - 4;
        wordEl.style.transform = `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
      });

      wordEl.addEventListener('mouseleave', () => {
        wordEl.style.color = '';
        wordEl.style.transform = '';
        chars.forEach(chEl => { chEl.style.transform = ''; });
      });

      ctaTitle.appendChild(wordEl);
    });
  });
}

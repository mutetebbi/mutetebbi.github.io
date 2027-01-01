// Ana ekrana eklenen uygulama: alt menü ve internetsiz okuma
if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
if (matchMedia('(display-mode: standalone)').matches || navigator.standalone) {
  const D = {
    '': ['Ana sayfa', '<path d="M4 11.5 12 5l8 6.5V20h-5.5v-5h-5v5H4z"/>'],
    'arsiv.html': ['Arşiv', '<circle cx="11" cy="11" r="6"/><path d="m15.5 15.5 4.5 4.5"/>'],
    'analiz.html': ['Analizler', '<path d="M12 7c-2-1.6-4.6-2-8-2v13c3.4 0 6 .4 8 2 2-1.6 4.6-2 8-2V5c-3.4 0-6 .4-8 2zm0 0v13"/>'],
    'istatistik.html': ['İstatistikler', '<path d="M5 20v-7M12 20V5M19 20v-10"/>'],
    'izleme.html': ['İzleme', '<path d="M7 4h10v16l-5-4-5 4z"/>'],
  };
  const yer = location.pathname.split('/').pop().replace('index.html', '');
  const m = document.createElement('nav');
  m.className = 'altm';
  m.setAttribute('aria-label', 'Uygulama menüsü');
  m.innerHTML = Object.entries(D).map(([u, [ad, c]]) => `<a href="${u || './'}"${u === yer ? ' aria-current="page"' : ''}><svg viewBox="0 0 24 24" aria-hidden="true">${c}</svg>${ad}</a>`).join('');
  m.addEventListener('click', e => { const a = e.target.closest('[aria-current]'); if (a && !location.hash) { e.preventDefault(); scrollTo({ top: 0, behavior: 'smooth' }); } });
  document.documentElement.classList.add('uyg');
  document.body.append(m);
}

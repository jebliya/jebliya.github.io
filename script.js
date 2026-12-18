// ===== NAVBAR SCROLL =====
const navbar = document.getElementById('navbar');
window.addEventListener('scroll', () => {
  if (navbar) navbar.classList.toggle('scrolled', window.scrollY > 40);
});

// ===== MOBILE MENU =====
const navToggle = document.getElementById('navToggle');
const navLinks = document.getElementById('navLinks');
if (navToggle && navLinks) {
  navToggle.addEventListener('click', () => {
    const isOpen = navLinks.classList.toggle('open');
    navToggle.setAttribute('aria-expanded', String(isOpen));
  });
  navLinks.querySelectorAll('.nav-link').forEach(link => link.addEventListener('click', () => {
    navLinks.classList.remove('open');
    navToggle.setAttribute('aria-expanded', 'false');
  }));
}

// ===== AOS (Appear On Scroll) =====
const aosEls = document.querySelectorAll('[data-aos]');
if (aosEls.length) {
  const aosObs = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => entry.target.classList.add('visible'), i * 80);
        aosObs.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });
  aosEls.forEach(el => aosObs.observe(el));
}

// ===== STAT COUNTERS =====
document.querySelectorAll('.counter').forEach(c => {
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        const target = +c.dataset.target;
        let cur = 0;
        const step = target / 40;
        const timer = setInterval(() => {
          cur += step;
          if (cur >= target) { cur = target; clearInterval(timer); c.textContent = target + '+'; }
          else { c.textContent = Math.floor(cur); }
        }, 40);
        obs.unobserve(c);
      }
    });
  }, { threshold: 0.5 });
  obs.observe(c);
});

// ===== ACTIVE NAV LINK =====
const sections = document.querySelectorAll('main > section[id]');
const navLinksAll = document.querySelectorAll('.nav-link');
if (sections.length && navLinksAll.length) {
  const updateActiveNav = () => {
    const activePoint = window.scrollY + (navbar ? navbar.offsetHeight : 0) + 80;
    let activeSectionId = '';

    sections.forEach(section => {
      if (section.offsetTop <= activePoint) activeSectionId = section.id;
    });

    navLinksAll.forEach(link => {
      link.classList.toggle('active', link.getAttribute('href') === '#' + activeSectionId);
    });
  };

  window.addEventListener('scroll', updateActiveNav, { passive: true });
  window.addEventListener('hashchange', updateActiveNav);
  updateActiveNav();
}

// ===== EXPERIENCE FILTERS =====
const experienceFilters = document.querySelectorAll('[data-exp-filter]');
const experienceCards = document.querySelectorAll('[data-exp-category]');

function filterExperiences(category) {
  experienceFilters.forEach(button => {
    const isActive = button.dataset.expFilter === category;
    button.classList.toggle('active', isActive);
    button.setAttribute('aria-pressed', String(isActive));
  });

  experienceCards.forEach(card => {
    card.hidden = card.dataset.expCategory !== category;
  });
}

experienceFilters.forEach(button => {
  button.addEventListener('click', () => filterExperiences(button.dataset.expFilter));
});


if (experienceFilters.length) {
  const activeFilter = document.querySelector('[data-exp-filter].active');
  filterExperiences(activeFilter ? activeFilter.dataset.expFilter : 'stage');
}

// ===== LIGHTBOX =====
function openLightbox(el, type) {
  const lightbox = document.getElementById('lightbox');
  const lbImg = document.getElementById('lightbox-img');
  const lbVideo = document.getElementById('lightbox-video');
  if (!lightbox) return;

  if (type === 'img') {
    lbImg.src = el.src;
    lbImg.style.display = 'block';
    lbVideo.style.display = 'none';
    lbVideo.pause();
  } else if (type === 'video') {
    const source = el.querySelector('source') || el;
    lbVideo.querySelector('source').src = source.src || el.src;
    lbVideo.load();
    lbVideo.style.display = 'block';
    lbImg.style.display = 'none';
  }
  lightbox.classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeLightbox(e) {
  const lightbox = document.getElementById('lightbox');
  const lbVideo = document.getElementById('lightbox-video');
  if (e.target === lightbox || e.target.classList.contains('lightbox-close')) {
    lightbox.classList.remove('active');
    document.body.style.overflow = '';
    if (lbVideo) lbVideo.pause();
  }
}

// Close lightbox on Escape key
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    const lightbox = document.getElementById('lightbox');
    if (lightbox && lightbox.classList.contains('active')) {
      lightbox.classList.remove('active');
      document.body.style.overflow = '';
      const lbVideo = document.getElementById('lightbox-video');
      if (lbVideo) lbVideo.pause();
    }
  }
});

// ===== CONTACT FORM =====
const contactForm = document.getElementById('contactForm');
if (contactForm) {
  contactForm.addEventListener('submit', function (e) {
    const btn = this.querySelector('#btn-send');
    if (btn) btn.textContent = 'Envoi en cours…';
    setTimeout(() => {
      const success = document.getElementById('form-success');
      if (success) success.classList.remove('hidden');
      if (btn) btn.textContent = 'Message envoyé ✓';
    }, 1200);
  });
}

const flowerCursorEffects = window.matchMedia(
  '(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)'
);

if (flowerCursorEffects.matches) {
  document.addEventListener('pointerdown', event => {
    if (event.pointerType !== 'mouse' || event.button !== 0) return;

    const bloom = document.createElement('span');
    bloom.className = 'cursor-bloom';
    bloom.setAttribute('aria-hidden', 'true');
    bloom.style.left = `${event.clientX}px`;
    bloom.style.top = `${event.clientY}px`;
    document.body.appendChild(bloom);

    window.setTimeout(() => bloom.remove(), 760);
  }, { passive: true });
}

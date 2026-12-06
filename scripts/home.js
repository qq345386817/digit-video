(() => {
  'use strict';

  const root = document.documentElement;
  const $ = (selector, scope = document) => scope.querySelector(selector);
  const $$ = (selector, scope = document) => [...scope.querySelectorAll(selector)];
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const sticky = matchMedia('(min-width: 961px) and (min-height: 620px)');
  const rtl = root.dir === 'rtl' ? -1 : 1;
  const observe = (callback, options) => new IntersectionObserver(callback, options);
  const jump = (element, smooth = false) => {
    element.scrollIntoView({ behavior: smooth && !motion.matches ? 'smooth' : 'auto' });
  };
  const clamp = (value, max) => Math.max(0, Math.min(max, value));
  const tc = ms => `${String(Math.floor(ms / 60000)).padStart(2, '0')}:${String(Math.floor(ms / 1000) % 60).padStart(2, '0')}.${String(ms % 1000).padStart(3, '0')}`;

  const duo = $('.home-duo');
  const stage = $('.duo-stage', duo);
  const tryCopy = $('.try-copy', duo);
  const review = $('.stage-try', stage);
  const workspace = $('.stage-workspace', stage);
  const times = review.dataset.frames.split(',').map(Number);
  const range = $('#frame-range', review);
  const candidate = $('.candidate', review);
  const image = $('img', candidate);
  const timestamp = $('time', candidate);
  const delta = $('.delta', review);
  const pick = $('[data-pick]', review);
  const pickLabel = pick.textContent;
  const candidateLabel = $('figcaption span', candidate).textContent;
  const steps = $$('[data-step]', review);
  const completed = $$('[data-try-step]', tryCopy);
  let frame = +range.value;
  let picked = -1;

  function showFrame(index) {
    frame = clamp(index, times.length - 1);
    const time = tc(times[frame]);
    const difference = times[frame] - times[3];
    const isPicked = picked === frame;
    image.src = `/images/demo/step-${String(frame + 1).padStart(2, '0')}.webp`;
    image.alt = `${candidateLabel} · ${time}`;
    timestamp.textContent = time;
    delta.textContent = `${difference < 0 ? '−' : difference > 0 ? '+' : ''}${Math.abs(difference)} ms`;
    range.value = frame;
    range.setAttribute('aria-valuetext', time);
    candidate.classList.remove('pick-flash');
    candidate.classList.toggle('is-picked', isPicked);
    pick.setAttribute('aria-pressed', isPicked);
    pick.textContent = isPicked ? pick.dataset.done : pickLabel;
    steps[0].setAttribute('aria-disabled', frame === 0);
    steps[1].setAttribute('aria-disabled', frame === times.length - 1);
  }

  range.addEventListener('input', () => {
    completed[0].classList.add('step-done');
    showFrame(+range.value);
  });
  function stepFrame(step) {
    if (clamp(frame + step, times.length - 1) === frame) return;
    completed[1].classList.add('step-done');
    showFrame(frame + step);
  }
  steps.forEach(button => button.addEventListener('click', () => stepFrame(+button.dataset.step)));
  review.addEventListener('keydown', event => {
    if (event.target === range || !['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
    event.preventDefault();
    stepFrame((event.key === 'ArrowRight' ? 1 : -1) * rtl);
  });
  pick.addEventListener('click', () => {
    picked = picked === frame ? -1 : frame;
    completed[2].classList.toggle('step-done', picked !== -1);
    showFrame(frame);
    if (picked !== -1) candidate.classList.add('pick-flash');
  });
  showFrame(frame);

  let scheduled = false;
  function updateStage() {
    scheduled = false;
    const h = document.documentElement.clientHeight;
    const p = clamp((h * .94 - tryCopy.getBoundingClientRect().top) / (h * .64), 1);
    const showTry = (p >= .38 && !workspace.contains(document.activeElement)) || review.contains(document.activeElement);
    stage.style.setProperty('--duo-p', motion.matches ? 0 : p.toFixed(3));
    stage.dataset.mode = showTry ? 'try' : 'hero';
    workspace.inert = sticky.matches && showTry;
    review.inert = sticky.matches && !showTry;
  }
  function scheduleStage() {
    if (!scheduled) {
      scheduled = true;
      requestAnimationFrame(updateStage);
    }
  }

  const cropRatios = [16 / 9, 16 / 9, 9 / 16, 1, 4 / 3];
  function choiceGroup(name, select) {
    const buttons = $$(`[data-${name}]`);
    const change = index => {
      buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === index));
      select(index);
    };
    buttons.forEach((button, index) => button.addEventListener('click', () => change(index)));
    change(0);
  }
  const crop = $('.crop-viewport');
  choiceGroup('crop', index => {
    const relative = cropRatios[index] / (16 / 9);
    crop.style.setProperty('--crop-x', `${Math.max(0, (1 - relative) * 50)}%`);
    crop.style.setProperty('--crop-y', `${Math.max(0, (1 - 1 / relative) * 50)}%`);
    crop.dataset.cropped = String(index !== 0);
  });
  ['sheet', 'mac'].forEach(name => {
    const details = $$(`[data-${name}-detail]`);
    choiceGroup(name, index => details.forEach((detail, i) => { detail.hidden = i !== index; }));
  });

  const animation = $('#frame-animation');
  const play = $('[data-play]', animation);
  const playLabel = play.textContent;
  const reverse = $('[data-reverse]', animation);
  const duration = $('[data-duration]', animation);
  const stills = $$('[data-sequence]', animation);
  const sequenceImage = $('.sequence-preview img', animation);
  const sequenceTime = $('.sequence-preview time', animation);
  let current = 0;
  let backwards = false;
  let playing = false;
  let timer;

  const sequenceTitle = sequenceImage.alt;
  function showStill(index) {
    current = (index + stills.length) % stills.length;
    const still = $('img', stills[current]);
    sequenceImage.src = still.getAttribute('src');
    sequenceImage.alt = `${sequenceTitle} · ${still.dataset.time}`;
    sequenceTime.textContent = still.dataset.time;
    stills.forEach((button, i) => button.setAttribute('aria-pressed', current === i));
  }
  function waitForNext() {
    clearTimeout(timer);
    if (playing) timer = setTimeout(() => {
      showStill(current + (backwards ? -1 : 1));
      waitForNext();
    }, +duration.value);
  }
  function setPlaying(value) {
    playing = value;
    play.textContent = playing ? play.dataset.pause : playLabel;
    waitForNext();
  }
  play.addEventListener('click', () => setPlaying(!playing));
  reverse.addEventListener('click', () => {
    backwards = !backwards;
    reverse.setAttribute('aria-pressed', backwards);
  });
  duration.addEventListener('change', waitForNext);
  stills.forEach((button, index) => button.addEventListener('click', () => {
    setPlaying(false);
    showStill(index);
  }));
  document.addEventListener('visibilitychange', () => { if (document.hidden) setPlaying(false); });
  motion.addEventListener('change', () => {
    if (motion.matches) setPlaying(false);
    scheduleStage();
  });

  const tablist = $('.studio-tabs');
  const tabs = $$('button', tablist);
  const panels = tabs.map(tab => document.getElementById(tab.getAttribute('aria-controls')));
  tablist.setAttribute('role', 'tablist');
  tabs.forEach((tab, index) => {
    tab.setAttribute('role', 'tab');
    panels[index].setAttribute('role', 'tabpanel');
    panels[index].setAttribute('aria-labelledby', tab.id);
    panels[index].tabIndex = 0;
  });
  function activate(index) {
    tabs.forEach((tab, i) => {
      tab.setAttribute('aria-selected', i === index);
      tab.tabIndex = i === index ? 0 : -1;
      panels[i].hidden = i !== index;
    });
    if (panels[index] !== animation) setPlaying(false);
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => activate(index));
    tab.addEventListener('keydown', event => {
      const direction = { ArrowRight: rtl, ArrowLeft: -rtl }[event.key];
      let next = (index + direction + tabs.length) % tabs.length;
      if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = tabs.length - 1;
      else if (!direction) return;
      event.preventDefault();
      activate(next);
      tabs[next].focus();
    });
  });

  const updateHash = (initial = false) => {
    const target = document.getElementById(location.hash.slice(1));
    const panel = target?.closest('.studio-panel');
    if (panel) activate(panels.indexOf(panel));
    else if (initial) activate(0);
    if (target) {
      const details = target.closest('details');
      if (details) details.open = true;
      const reveal = target.closest('[data-reveal]') || $('[data-reveal]', target);
      if (reveal) reveal.dataset.in = '';
      requestAnimationFrame(() => { jump(target); scheduleStage(); });
    }
  };
  $$('a[href="#try-it"]').forEach(link => link.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    if (location.hash !== '#try-it') history.pushState(null, '', '#try-it');
    $('#try-title').focus({ preventScroll: true });
    jump(tryCopy, true);
    scheduleStage();
  }));
  window.addEventListener('hashchange', () => updateHash());

  if ('IntersectionObserver' in window) {
    observe(([entry]) => $('.topbar').classList.toggle('is-scrolled', !entry.isIntersecting))
      .observe($('.topbar-sentinel'));
    observe(([entry]) => {
      window.removeEventListener('scroll', scheduleStage);
      if (entry.isIntersecting) window.addEventListener('scroll', scheduleStage, { passive: true });
      scheduleStage();
    }, { rootMargin: '150px 0px' }).observe(duo);
    const reveal = observe((entries, observer) => entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      entry.target.dataset.in = '';
      observer.unobserve(entry.target);
    }), { threshold: .14, rootMargin: '0px 0px -8% 0px' });
    $$('[data-reveal]').forEach(element => reveal.observe(element));
    root.classList.add('observe-ready');
    observe(([entry]) => { if (!entry.isIntersecting) setPlaying(false); }).observe(animation);
  } else {
    window.addEventListener('scroll', scheduleStage, { passive: true });
  }
  duo.addEventListener('focusin', scheduleStage);
  duo.addEventListener('focusout', scheduleStage);
  window.addEventListener('resize', scheduleStage, { passive: true });
  root.classList.add('js-ready');
  updateStage();
  updateHash(true);
  requestAnimationFrame(() => requestAnimationFrame(() => root.classList.add('stage-animated')));
})();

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

  const reelBox = $('#video-showcase');
  if (reelBox) {
    const reelVideo = $('video', reelBox);
    const reelBtn = $('[data-reel-toggle]', reelBox);
    const syncReelBtn = (running) => {
      reelBtn.setAttribute('aria-pressed', String(running));
      reelBtn.textContent = running ? reelBtn.dataset.pause : reelBtn.dataset.play;
    };
    const toggleReel = () => {
      if (reelVideo.paused) {
        reelVideo.play().then(() => syncReelBtn(true)).catch(() => syncReelBtn(false));
      } else {
        reelVideo.pause();
        syncReelBtn(false);
      }
    };
    reelBtn.addEventListener('click', toggleReel);
    reelVideo.addEventListener('click', toggleReel);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && !reelVideo.paused) {
        reelVideo.pause();
        syncReelBtn(false);
      }
    });
    motion.addEventListener('change', () => {
      if (motion.matches && !reelVideo.paused) {
        reelVideo.pause();
        syncReelBtn(false);
      }
    });
    if ('IntersectionObserver' in window) {
      observe(([entry]) => {
        if (!entry.isIntersecting && !reelVideo.paused) {
          reelVideo.pause();
          syncReelBtn(false);
        }
      }).observe(reelBox);
    }
  }

  const pg = $('#showcase-playground');
  if (pg) {
    const cv = $('#showcase-canvas', pg), cx = cv.getContext('2d');
    const st = { p: 0, c: 1, l: 0, r: 0, b: 1, d: 0 };
    const pals = [
      ['#1b3b5e', '#4c2b6e', '#a7f3d0', 0],
      ['#291445', '#63338f', '#d8b4fe', 0],
      ['#0d0d14', '#242133', '#8b73d9', 0],
      ['#f5f2ef', '#e0dbea', '#ffffff', 1]
    ];
    const dims = [[960, 540], [880, 660], [720, 720], [630, 840]];
    const imgs = ['/images/demo/seq-05.webp', '/images/demo/step-04.webp'].map(src => {
      const im = new Image(); im.onload = drawPg; im.src = src; return im;
    });
    const rr = (x, y, w, h, rad) => { cx.beginPath(); cx.roundRect(x, y, w, h, rad); };
    function drawCard(im, x, y, w, h, lbl) {
      const hh = st.c === 1 ? 26 : 0, bz = st.c === 2 ? 9 : 0, rad = Math.max(8, Math.min(20, w * .03));
      cx.save(); cx.shadowColor = pals[st.p][3] ? 'rgba(20,12,40,.22)' : 'rgba(5,2,15,.52)';
      cx.shadowBlur = 34; cx.shadowOffsetY = 14;
      rr(x, y, w, h, rad); cx.fillStyle = st.c === 1 && pals[st.p][3] ? '#f7f5f9' : '#1b1426'; cx.fill(); cx.restore();
      cx.save(); rr(x, y, w, h, rad); cx.clip();
      if (hh) {
        ['#fa6159', '#fcbc3f', '#3dc761'].forEach((col, i) => {
          cx.fillStyle = col; cx.beginPath(); cx.arc(x + 14 + i * 15, y + hh / 2, 4.5, 0, 7); cx.fill();
        });
      }
      const ix = x + bz, iy = y + hh + bz, iw = w - bz * 2, ih = h - hh - bz * 2;
      if (im.complete && im.naturalWidth) cx.drawImage(im, ix, iy, iw, ih);
      if (st.d && !st.l) {
        const bx = ix + iw * .56, by = iy + ih * .62, bw = iw * .30, bh = ih * .16;
        for (let r = 0; r < 4; r++) for (let c = 0; c < 6; c++) {
          cx.fillStyle = (r + c) % 2 ? 'rgba(40,32,60,.82)' : 'rgba(130,115,160,.82)';
          cx.fillRect(bx + c * bw / 6, by + r * bh / 4, bw / 6 + 1, bh / 4 + 1);
        }
        const px = ix + iw * .32, py = iy + ih * .36;
        cx.strokeStyle = '#fff'; cx.lineWidth = 7; cx.beginPath(); cx.moveTo(px + 20, py + 12); cx.lineTo(px + 86, py + 58); cx.stroke();
        cx.strokeStyle = '#f59e0b'; cx.lineWidth = 3.5; cx.stroke();
        cx.fillStyle = '#7c3aed'; cx.beginPath(); cx.arc(px, py, 16, 0, 7); cx.fill();
        cx.strokeStyle = '#fff'; cx.lineWidth = 2.5; cx.stroke();
        cx.fillStyle = '#fff'; cx.font = '700 16px ui-sans-serif,system-ui'; cx.textAlign = 'center'; cx.textBaseline = 'middle';
        cx.fillText('1', px, py + 1);
      }
      cx.restore();
      cx.strokeStyle = pals[st.p][3] ? 'rgba(0,0,0,.12)' : 'rgba(255,255,255,.22)'; cx.lineWidth = 1.5; rr(x, y, w, h, rad); cx.stroke();
      if (lbl) {
        cx.font = '600 13px ui-monospace,monospace';
        const tw = cx.measureText(lbl).width + 20, pw = Math.min(w, tw), ph = 26, px = x + (w - pw) / 2, py = y + h + 10;
        rr(px, py, pw, ph, 13); cx.fillStyle = pals[st.p][3] ? '#291c3d' : 'rgba(15,8,28,.82)'; cx.fill();
        cx.fillStyle = '#fff'; cx.textAlign = 'center'; cx.textBaseline = 'middle'; cx.fillText(lbl, px + pw / 2, py + ph / 2 + .5);
      }
    }
    function drawPg() {
      const [W, H] = dims[st.r], [c1, c2, gl, lt] = pals[st.p];
      cv.width = W; cv.height = H;
      const g = cx.createLinearGradient(0, 0, W, H); g.addColorStop(0, c1); g.addColorStop(1, c2);
      cx.fillStyle = g; cx.fillRect(0, 0, W, H);
      const rg = cx.createRadialGradient(W / 2, H / 2, 10, W / 2, H / 2, Math.max(W, H) * .55);
      rg.addColorStop(0, gl + '40'); rg.addColorStop(1, gl + '00'); cx.fillStyle = rg; cx.fillRect(0, 0, W, H);
      cx.fillStyle = lt ? 'rgba(0,0,0,.06)' : 'rgba(255,255,255,.06)';
      for (let y = 16; y < H; y += 30) for (let x = 16; x < W; x += 30) { cx.beginPath(); cx.arc(x, y, 1.3, 0, 7); cx.fill(); }
      const pad = 42, bot = st.b ? 44 : 0, hh = st.c === 1 ? 26 : 0, bz = st.c === 2 ? 9 : 0;
      const fit = (iw, ih, aw, ah) => { const s = Math.min(aw / iw, ah / ih); return [iw * s, ih * s]; };
      if (!st.l) {
        const [cw, ch] = fit(16, 9, W - pad * 2 - bz * 2, H - pad * 2 - bot - hh - bz * 2);
        const fw = cw + bz * 2, fh = ch + hh + bz * 2;
        drawCard(imgs[0], (W - fw) / 2, (H - bot - fh) / 2, fw, fh, st.b ? '#1 · 00:18.750' : '');
      } else {
        const gap = 22, cw = (W - pad * 2 - gap) / 2 - bz * 2;
        const [dw, dh] = fit(16, 9, cw, H - pad * 2 - bot - hh - bz * 2);
        const fw = dw + bz * 2, fh = dh + hh + bz * 2, sx = (W - (fw * 2 + gap)) / 2, sy = (H - bot - fh) / 2;
        drawCard(imgs[0], sx, sy, fw, fh, st.b ? '00:18.750' : '');
        drawCard(imgs[1], sx + fw + gap, sy, fw, fh, st.b ? '00:50.375' : '');
      }
    }
    const bind = (attr, key) => {
      const bs = $$(`[data-sc-${attr}]`, pg);
      bs.forEach((b, i) => {
        b.setAttribute('aria-pressed', i === st[key]);
        b.addEventListener('click', () => {
          st[key] = i; bs.forEach((o, j) => o.setAttribute('aria-pressed', j === i)); drawPg();
        });
      });
    };
    bind('preset', 'p'); bind('chrome', 'c'); bind('layout', 'l'); bind('ratio', 'r');
    const bg = $('[data-sc-badge]', pg), rg = $('[data-sc-redact]', pg);
    bg.addEventListener('click', () => { st.b = st.b ? 0 : 1; bg.setAttribute('aria-pressed', !!st.b); drawPg(); });
    rg.addEventListener('click', () => { st.d = st.d ? 0 : 1; rg.setAttribute('aria-pressed', !!st.d); drawPg(); });
    drawPg();
  }

  root.classList.add('js-ready');
  updateStage();
  updateHash(true);
  requestAnimationFrame(() => requestAnimationFrame(() => root.classList.add('stage-animated')));
})();

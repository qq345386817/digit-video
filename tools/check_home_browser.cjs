// Run against tools/serve_preview.py with Playwright installed outside the site.
const assert = require('node:assert/strict');
const { mkdir } = require('node:fs/promises');
const { join } = require('node:path');
const { chromium } = require('playwright');

const base = process.env.DIGIT_PREVIEW_URL || 'http://127.0.0.1:8765';
const captures = process.env.DIGIT_QA_CAPTURES;
const locales = ['', 'zh-Hans/', 'zh-Hant/', 'es-ES/', 'id/', 'it/', 'ar-SA/', 'ja/',
  'ko/', 'de-DE/', 'fr-FR/', 'pt-BR/'];
const all = ['#workflow', '#output-studio', '#use-cases', '#mac-workflow',
  '#platforms', '#workflow-guides', '#faq', '.download-section'];

async function capture(page, name) {
  if (captures) await page.screenshot({ path: join(captures, name + '.png'), animations: 'disabled' });
}

async function assertFits(page, label) {
  assert(await page.evaluate(() => {
    const root = document.documentElement;
    return root.scrollWidth <= root.clientWidth + 1;
  }), 'Horizontal overflow: ' + label);
}

async function verifyImages(page, scope) {
  for (const image of await page.locator(`${scope} img:visible`).all()) {
    await image.scrollIntoViewIfNeeded();
    await image.evaluate(async img => {
      await img.decode();
      if (img.currentSrc.endsWith('.webp') &&
          (img.naturalWidth !== +img.getAttribute('width') || img.naturalHeight !== +img.getAttribute('height'))) {
        throw new Error('Incorrect intrinsic dimensions: ' + img.currentSrc);
      }
    });
  }
}

async function assertAnchor(page, fragment) {
  await page.waitForFunction(hash => {
    const element = document.querySelector(hash);
    if (!element || !element.getClientRects().length) return false;
    const top = element.getBoundingClientRect().top;
    const bar = document.querySelector('.topbar').getBoundingClientRect();
    return top >= bar.bottom - 2 && top < innerHeight / 2;
  }, fragment);
}

async function main() {
  if (captures) await mkdir(captures, { recursive: true });
  const browser = await chromium.launch({ executablePath: process.env.DIGIT_CHROME_PATH || undefined });
  const problems = new Set();
  let layoutCount = 0;
  function monitor(page) {
    page.on('pageerror', error => problems.add(error.message));
    page.on('response', response => {
      if (response.url().startsWith(base) && response.status() >= 400) {
        problems.add(`${response.status()} ${response.url()}`);
      }
    });
    page.on('requestfailed', request => {
      const error = request.failure().errorText;
      if (request.url().startsWith(base) && error !== 'net::ERR_ABORTED') problems.add(error + ' ' + request.url());
    });
  }

  try {
    for (const colorScheme of ['light', 'dark']) {
      for (const viewport of [{ width: 1440, height: 900 }, { width: 960, height: 900 }, { width: 390, height: 844 }]) {
        const page = await browser.newPage({ viewport, colorScheme, hasTouch: viewport.width === 390 });
        monitor(page);
        for (const locale of locales) {
          const label = `${locale || 'en/'} ${viewport.width} ${colorScheme}`;
          await page.goto(`${base}/${locale}`);
          await page.waitForSelector('html.js-ready', { state: 'attached' });
          assert.equal(await page.getAttribute('html', 'dir'), locale === 'ar-SA/' ? 'rtl' : 'ltr');
          assert.equal(await page.locator('h1').count(), 1);
          assert(await page.locator('.hero-screenshot').evaluate(img => img.complete && img.naturalWidth === 1208));
          await assertFits(page, label);
          assert.equal(await page.locator('.stage-sticky').evaluate(el => getComputedStyle(el).position),
            viewport.width > 960 ? 'sticky' : 'static');
          assert.equal(await page.locator('.topbar').evaluate(el => getComputedStyle(el).position), 'sticky');
          if (captures && ['','ar-SA/','zh-Hans/','de-DE/','ja/'].includes(locale) && viewport.width !== 960) {
            await capture(page, `hero-${locale.replace('/', '') || 'en'}-${viewport.width}-${colorScheme}`);
          }
          for (const selector of all) {
            await page.locator(selector).scrollIntoViewIfNeeded();
            assert(await page.locator(selector).isVisible(), label + ' ' + selector);
            await assertFits(page, label + ' ' + selector);
            await verifyImages(page, selector);
          }
          ++layoutCount;
        }
        await page.close();
      }
    }

    const page = await browser.newPage({ viewport: { width: 1440, height: 915 } });
    monitor(page);
    await page.addInitScript(() => {
      window.homeVitals = { cls: 0, lcp: null, time: 0 };
      new PerformanceObserver(list => {
        for (const entry of list.getEntries()) {
          window.homeVitals.lcp = entry.element?.className;
          window.homeVitals.time = Math.round(entry.startTime);
        }
      }).observe({ type: 'largest-contentful-paint', buffered: true });
      new PerformanceObserver(list => {
        for (const entry of list.getEntries()) if (!entry.hadRecentInput) window.homeVitals.cls += entry.value;
      }).observe({ type: 'layout-shift', buffered: true });
    });
    await page.goto(base);
    await page.waitForFunction(() => window.homeVitals.lcp === 'hero-screenshot');
    const vitals = await page.evaluate(() => window.homeVitals);
    assert(vitals.cls < .01, JSON.stringify(vitals));
    console.log('Desktop LCP and CLS:', JSON.stringify(vitals));
    await page.evaluate(() => window.scrollTo(0, 220));
    await page.waitForFunction(() => document.querySelector('.topbar').classList.contains('is-scrolled'));
    assert(Math.abs((await page.locator('.stage-sticky').boundingBox()).y - 88) < 3);
    assert.equal(await page.getAttribute('.duo-stage', 'data-mode'), 'hero');
    await page.locator('.hero-copy a[href="#try-it"]').click();
    await page.waitForFunction(() => document.querySelector('.duo-stage').dataset.mode === 'try');
    await page.locator('.candidate time').waitFor();
    assert.equal(await page.locator('.selected time').textContent(), '00:50.375');
    assert.equal(await page.locator('.candidate time').textContent(), '00:50.417');
    assert.equal(await page.locator('.delta').textContent(), '+42 ms');
    await page.locator('[data-step="-1"]').click();
    assert.equal(await page.locator('.candidate time').textContent(), '00:50.375');
    const timeline = page.locator('#frame-range');
    await timeline.press('End');
    assert.equal(await page.locator('.candidate time').textContent(), '00:50.583');
    assert.equal(await page.getAttribute('[data-step="1"]', 'aria-disabled'), 'true');
    await page.locator('[data-pick]').click();
    assert.equal(await page.locator('.step-done').count(), 3);
    assert.equal(await page.getAttribute('[data-pick]', 'aria-pressed'), 'true');
    await capture(page, 'compare-en');
    for (const [index, ratio] of [16 / 9, 16 / 9, 9 / 16, 1, 4 / 3].entries()) {
      await page.locator(`[data-crop="${index}"]`).click();
      assert.equal(await page.getAttribute(`[data-crop="${index}"]`, 'aria-pressed'), 'true');
      await page.waitForFunction(expected => {
        const { width, height } = document.querySelector('.crop-line').getBoundingClientRect();
        return Math.abs(width / height - expected) < .015;
      }, ratio);
      if (index === 2) await capture(page, 'cover-vertical-en');
    }

    await page.locator('#output-tab-0').press('ArrowRight');
    assert.equal(await page.getAttribute('#output-tab-1', 'aria-selected'), 'true');
    await page.locator('[data-sheet="1"]').click();
    assert(await page.locator('[data-sheet-detail="1"]').isVisible());
    assert(!(await page.locator('[data-sheet-detail="0"]').isVisible()));
    await page.locator('#output-tab-1').press('ArrowRight');
    await page.locator('#frame-animation').scrollIntoViewIfNeeded();
    await page.locator('[data-sequence="1"]').click();
    assert.equal(await page.getAttribute('[data-sequence="1"]', 'aria-pressed'), 'true');
    await page.locator('[data-duration]').selectOption('250');
    await page.locator('[data-reverse]').click();
    await page.locator('[data-play]').click();
    await page.waitForFunction(() => document.querySelector('[data-sequence="0"]').getAttribute('aria-pressed') === 'true');
    await page.locator('[data-play]').click();
    await capture(page, 'animation-en');
    await page.locator('#output-tab-2').press('End');
    await page.locator('[data-mac="1"]').click();
    assert(await page.locator('[data-mac-detail="1"]').isVisible());
    assert(!(await page.locator('[data-mac-detail="0"]').isVisible()));
    assert.equal(await page.locator('.store-qr img').getAttribute('src'), '/images/app-store-qr.svg');
    if (captures) await page.locator('.store-qr img').screenshot({ path: join(captures, 'app-store-qr.png') });
    await page.goto(base + '/#frame-animation');
    await assertAnchor(page, '#frame-animation');
    await page.goto(base + '/#frame-sampling');
    await assertAnchor(page, '#frame-sampling');
    assert(await page.locator('.technical details').evaluate(details => details.open));
    await page.goto(base + '/zh-Hans/#platforms');
    await assertAnchor(page, '#platforms');
    await page.waitForFunction(() => {
      const images = [...document.querySelectorAll('.platform-proof img')];
      return images.length === 2 && images.every(image => image.complete && image.naturalWidth > 0);
    });
    await capture(page, 'platforms-zh-Hans');
    await page.goto(base + '/#faq');
    await assertAnchor(page, '#faq');
    await page.locator('#faq summary').first().click();
    assert(await page.locator('#faq details').first().evaluate(details => details.open));
    await capture(page, 'faq-en');
    await page.close();

    const ar = await browser.newPage({
      viewport: { width: 390, height: 844 }, colorScheme: 'dark', reducedMotion: 'reduce', hasTouch: true,
    });
    monitor(ar);
    await ar.goto(base + '/ar-SA/#try-it');
    await assertAnchor(ar, '#try-it');
    assert(await ar.locator('.stage-try').isVisible());
    const arRange = ar.locator('#frame-range');
    await arRange.press('ArrowLeft');
    assert.equal(await arRange.inputValue(), '5', 'Native RTL range key should advance on ArrowLeft');
    await ar.locator('[data-step="-1"]').tap();
    assert.equal(await arRange.inputValue(), '4');
    await ar.locator('[data-pick]').press('ArrowLeft');
    assert.equal(await arRange.inputValue(), '5', 'Custom keyboard navigation should mirror the native RTL slider');
    await capture(ar, 'compare-ar-mobile');
    await ar.locator('#output-tab-0').press('ArrowLeft');
    assert.equal(await ar.getAttribute('#output-tab-1', 'aria-selected'), 'true');
    await ar.locator('#output-tab-1').press('ArrowLeft');
    assert.equal(await ar.getAttribute('[data-sequence="0"]', 'aria-pressed'), 'true');
    assert.equal(await ar.locator('[data-play]').textContent(), 'تشغيل');
    await ar.locator('[data-sequence="2"]').tap();
    assert.equal(await ar.getAttribute('[data-sequence="2"]', 'aria-pressed'), 'true');
    assert.equal(await ar.locator('.studio-panel').nth(2).evaluate(node => getComputedStyle(node).transitionDuration), '0s');
    await assertFits(ar, 'ar mobile animation');
    await ar.close();

    const fallback = await browser.newPage({ javaScriptEnabled: false, viewport: { width: 960, height: 860 } });
    monitor(fallback);
    for (const locale of ['', 'ar-SA/', 'ja/']) {
      await fallback.goto(`${base}/${locale}#frame-animation`);
      assert(await fallback.locator('.hero-screenshot').isVisible());
      const panels = fallback.locator('.studio-panel');
      for (const panel of await panels.all()) assert(await panel.isVisible());
      assert.match(await fallback.locator('#frame-animation').textContent(), /1\.4\.5/);
      assert(await fallback.locator('#frame-animation a[href*="video-frames-to-gif"]').isVisible());
      assert.equal(await fallback.locator('.studio-tabs').isVisible(), false);
      await fallback.locator('#faq summary').first().click();
      assert(await fallback.locator('#faq details').first().getAttribute('open') !== null);
      await assertFits(fallback, 'no-JS ' + locale);
    }
    await capture(fallback, 'no-js-ja');
    await fallback.close();

    const docs = ['help', 'video-cover-image-from-video', 'video-frames-to-gif-and-mp4',
      'batch-extract-video-frames-on-mac', 'support', 'privacy-policy'];
    for (const colorScheme of ['light', 'dark']) {
      const doc = await browser.newPage({ viewport: { width: 390, height: 844 }, colorScheme });
      monitor(doc);
      for (const locale of ['', 'ar-SA/']) {
        for (const slug of docs) {
          const response = await doc.goto(`${base}/${locale}${slug}`);
          assert(response.ok(), response.url());
          assert.equal(await doc.locator('script[src*="home.js"]').count(), 0);
          assert(await doc.locator('h1').isVisible());
          await assertFits(doc, locale + slug);
          await verifyImages(doc, 'main');
        }
      }
      await capture(doc, `privacy-ar-mobile-${colorScheme}`);
      await doc.close();
    }
    assert.deepEqual([...problems], []);
    console.log(`Passed ${layoutCount} locale/theme/viewport combinations, desktop and RTL touch/key controls, no-JS, deep links and 24 document checks.`);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });

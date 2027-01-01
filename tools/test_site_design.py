import json
import gzip
import re
import unittest

import build_site_design as design
import build_workflow_pages as pages


class WebsiteDesignTests(unittest.TestCase):
    def test_landing_translations(self):
        copy = json.loads((pages.ROOT / 'tools/landing-copy.json').read_text())
        self.assertEqual(set(copy), set(pages.LOCALES))
        for locale, content in copy.items():
            with self.subTest(locale=locale):
                self.assertEqual(set(content), set(copy['en']))
                self.assertEqual(len(content['title']), 2)
                self.assertEqual(len(content['steps']), 3)
                self.assertTrue(all(len(step) == 2 for step in content['steps']))
                self.assertTrue(all(content.values()))
                demo = content['demo']
                self.assertEqual(set(demo), set(copy['en']['demo']))
                self.assertTrue(all(demo.values()))
                for key, size in {'steps': 3, 'tabs': 4, 'sheetModes': 2,
                                  'sheetDetails': 2, 'batchViews': 2, 'scenes': 3}.items():
                    self.assertEqual(len(demo[key]), size)
                if locale != 'en':
                    for key in ('title', 'intro', 'download', 'androidDownload', 'skip'):
                        self.assertNotEqual(content[key], copy['en'][key])
                    for key in ('tryTitle', 'tryIntro', 'openDemo', 'previous', 'next', 'studioIntro', 'scan'):
                        self.assertNotEqual(demo[key], copy['en']['demo'][key])

    def test_design_tokens_current(self):
        self.assertEqual((pages.ROOT / 'style/tokens.css').read_text(), design.stylesheet())

    def test_design_artifact_and_embedded_system(self):
        root = pages.ROOT / 'tools/design'
        canvas = json.loads((root / 'canvas.json').read_text())
        self.assertEqual(canvas['title'], 'Dig It Website')
        self.assertEqual(set(canvas['order']), set(canvas['boards']))
        for file, board in canvas['boards'].items():
            text = (root / file).read_text()
            self.assertIn('<script src="./support.js"></script>', text)
            self.assertIn('class Component extends DCLogic', text)
            self.assertEqual(board['expand'], 'fill')
            self.assertNotIn('data:', text)
        system = pages.ROOT / 'tools/design-system'
        self.assertEqual(json.loads((root / 'ds/digit/tokens.json').read_text()),
                         json.loads((system / 'tokens.json').read_text()))
        self.assertTrue((system / 'README.md').is_file())
        self.assertTrue((system / 'components/Cover/preview.html').is_file())

    def test_semantic_color_contrast(self):
        tokens = json.loads((pages.ROOT / 'tools/design-system/tokens.json').read_text())
        colors = {item['name']: item['value'] for item in tokens['color']['tokens']}

        def luminance(value):
            if isinstance(value, dict):
                value = value[theme]
            channels = [int(value[index:index + 2], 16) / 255 for index in (1, 3, 5)]
            channels = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
            return sum(v * weight for v, weight in zip(channels, (.2126, .7152, .0722)))

        for theme in ('light', 'dark'):
            pairs = [(text, surface) for text in ('text', 'muted', 'primary', 'primary-dark', 'accent')
                     for surface in ('bg', 'surface', 'surface-strong', 'bg-tint')]
            pairs += [('on-primary', 'primary'), ('on-primary', 'primary-dark')]
            pairs += [(text, surface) for text in ('stage-text', 'stage-muted', 'stage-focus')
                      for surface in ('stage', 'stage-surface')]
            for foreground, background in pairs:
                with self.subTest(theme=theme, pair=(foreground, background)):
                    high, low = sorted([luminance(colors[name]) for name in (foreground, background)], reverse=True)
                    self.assertGreaterEqual((high + .05) / (low + .05), 4.5)

    def test_generation_is_repeatable_and_all_pages_share_shell(self):
        pages.OUTPUTS.clear()
        date = re.search(r'<lastmod>([^<]+)', (pages.ROOT / 'sitemap.xml').read_text())[1]
        pages.build(date)
        for path, value in pages.OUTPUTS.items():
            with self.subTest(path=str(path.relative_to(pages.ROOT))):
                self.assertEqual(path.read_text(), value)
                if path.suffix == '.html':
                    self.assertEqual(value.count('class="skip-link"'), 1)
                    self.assertEqual(value.count('id="main-content"'), 1)
                    self.assertEqual(len(re.findall(r'<link[^>]*rel="stylesheet"', value)), 2)
                    self.assertIn('/style/tokens.css?v=', value)
                    self.assertIn('/style/base.css?v=', value)
                    self.assertEqual(value.count('/scripts/home.js?v='), int(path.name == 'index.html'))
        for locale in pages.LOCALES:
            home = pages.local_path(locale).read_text()
            self.assertIn('class="hero-screenshot"', home)
            self.assertIn('fetchpriority="high"', home)
            self.assertNotIn('class="still-grid"', home)
            self.assertIn('https://creativecommons.org/licenses/by/3.0/', home)
            self.assertIn('href="https://apps.apple.com/app/id6508171056"', home)
            self.assertIn(f'href="{pages.ANDROID_APK}"', home)
            for anchor in ('try-it', 'workflow', 'output-studio', 'use-cases', 'mac-workflow', 'platforms',
                           'frame-sampling', 'frame-delivery', 'workflow-guides', 'faq', 'frame-animation'):
                self.assertEqual(home.count(f'id="{anchor}"'), 1)
            self.assertIn(f'/images/review/{locale}-mac.webp', home)
            self.assertIn(f'/images/review/{locale}-iphone.webp', home)
            self.assertEqual(home.count('loading="eager"'), 1)
            self.assertEqual(len(re.findall(r'<img[^>]+/images/demo/[^>]+loading="lazy"', home)), 10)
            self.assertNotRegex(home, r'<section class="studio-panel"[^>]+ hidden')

    def test_demo_payload_and_timestamps(self):
        manifest = json.loads((pages.ROOT / 'tools/demo-media.json').read_text())
        self.assertEqual([frame['ms'] for frame in manifest['step']],
                         [50250, 50292, 50333, 50375, 50417, 50458, 50500, 50542, 50583])
        self.assertEqual(len(manifest['sequence']), 6)
        total = 0
        for group, dimensions, budget in (('step', (640, 360), 240_000), ('sequence', (640, 360), 140_000)):
            size = 0
            for frame in manifest[group]:
                self.assertEqual((frame['width'], frame['height']), dimensions)
                path = pages.ROOT / 'images/demo' / frame['file']
                self.assertEqual(path.stat().st_size, frame['bytes'])
                size += frame['bytes']
            self.assertLess(size, budget)
            total += size
        qr = pages.ROOT / 'images/app-store-qr.svg'
        self.assertLess(qr.stat().st_size, 3000)
        self.assertLess(total + qr.stat().st_size, 390_000)
        self.assertLess(len(gzip.compress((pages.ROOT / 'scripts/home.js').read_bytes())), 6000)

    def test_custom_product_page_routing_across_locales(self):
        for locale in pages.LOCALES:
            seen_ppids = set()
            for slug, (cpp_key, campaign) in pages.PAGE_CPP_ROUTING.items():
                ppid = pages.CPP_IDS[cpp_key]
                seen_ppids.add(ppid)
                expected = f'href="https://apps.apple.com/app/id6508171056?ppid={ppid}&amp;pt={pages.PROVIDER_TOKEN}&amp;ct={campaign}"'
                html = pages.local_path(locale, slug).read_text(encoding='utf-8')
                with self.subTest(locale=locale, slug=slug):
                    self.assertIn(expected, html)
            self.assertEqual(seen_ppids, set(pages.CPP_IDS.values()))


if __name__ == '__main__':
    unittest.main()

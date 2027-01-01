#!/usr/bin/env python3
"""Render localized workflow docs and their Markdown from one content source."""

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin


ROOT = Path(__file__).resolve().parents[1]
BASE = "https://digit-video.luopeike.com"
STORE = "https://apps.apple.com/app/id6508171056"
PROVIDER_TOKEN = "117873208"
ANDROID_APK = "https://dl.digit-video.luopeike.com/DigIt-1.4.8.apk"
CPP_IDS = {
    "keyframes": "b5a05704-4e66-4660-bdaf-f85adbbb1523",
    "cover": "4860460a-7973-4d70-ac58-3c3ad136727b",
    "compare": "dc893dec-1501-46f7-a577-d2e2b42b6525",
    "pdf_sheet": "82fac8ef-26e9-477a-8f84-140c036e287d",
    "gif_mp4": "85cb12e0-302a-459d-9e78-da6338005bc6",
    "offline": "f3324ec6-932f-4714-bb14-b8435b89fe1d",
}
LOCALES = {
    "en": ("", "en", "English"),
    "zh-Hans": ("zh-Hans", "zh-Hans", "简体中文"),
    "zh-Hant": ("zh-Hant", "zh-Hant", "繁體中文"),
    "es-ES": ("es-ES", "es", "Español"),
    "id": ("id", "id", "Bahasa Indonesia"),
    "it": ("it", "it", "Italiano"),
    "ar-SA": ("ar-SA", "ar", "العربية"),
    "ja": ("ja", "ja", "日本語"),
    "ko": ("ko", "ko", "한국어"),
    "de-DE": ("de-DE", "de", "Deutsch"),
    "fr-FR": ("fr-FR", "fr", "Français"),
    "pt-BR": ("pt-BR", "pt-BR", "Português (Brasil)"),
}
BATCH = "batch-extract-video-frames-on-mac"
CONTACT = "video-contact-sheet"
COVER = "video-cover-image-from-video"
STEPS = "turn-video-into-step-images"
ANIMATION = "video-frames-to-gif-and-mp4"
PAGE_CPP_ROUTING = {
    "extract-keyframes-from-video": ("keyframes", "web_keyframes"),
    COVER: ("cover", "web_cover"),
    BATCH: ("compare", "web_batch_compare"),
    CONTACT: ("pdf_sheet", "web_contact_sheet"),
    STEPS: ("pdf_sheet", "web_step_images"),
    ANIMATION: ("gif_mp4", "web_gif_mp4"),
    "help": ("offline", "web_help_offline"),
}


def store_cpp_url(cpp_key, campaign):
    return f"{STORE}?ppid={CPP_IDS[cpp_key]}&pt={PROVIDER_TOKEN}&ct={campaign}"


def page_store_url(page_slug):
    route = PAGE_CPP_ROUTING.get(page_slug)
    if not route:
        return STORE
    return store_cpp_url(route[0], route[1])


def rewrite_store_cta(html, page_slug):
    target = escape(page_store_url(page_slug), quote=True)
    return re.sub(
        r'(<a class="button primary" href=")https://apps\.apple\.com/app/id6508171056(?:\?[^"]*)?(")',
        lambda m: m.group(1) + target + m.group(2),
        html,
    )
START = "<!-- digit-workflows:start -->"
END = "<!-- digit-workflows:end -->"
MAIN_RE = re.compile(r"<main(?:\s[^>]*)?>(.*?)</main>", re.S)
SCHEMA_RE = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
BLOCK_RE = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
OUTPUTS = {}


def product_content():
    content = json.loads((ROOT / 'tools/workflow-content.json').read_text(encoding='utf-8'))
    animation = json.loads((ROOT / 'tools/animation-content.json').read_text(encoding='utf-8'))
    review = json.loads((ROOT / 'tools/frame-review-content.json').read_text(encoding='utf-8'))
    assert set(review) == set(LOCALES), 'Every locale needs frame-review translations'
    assert set(animation) == set(LOCALES), 'Every locale needs animation translations'
    keys = set(animation['en'])
    for locale, copy in content.items():
        assert set(animation[locale]) == keys, f'Incomplete animation translations: {locale}'
        copy.update(animation[locale])
        assert set(review[locale]) == set(review['en'])
        copy.update(review[locale])
        copy['faq'].append([copy['animationMotionQuestion'], copy['animationMotionAnswer']])
        copy['faq'].append([copy['undoQuestion'], copy['undoAnswer']])
    return content


class Tag(HTMLParser):
    def handle_starttag(self, name, attrs):
        self.attrs = dict(attrs)


def edit_tags(html, name, update):
    def replace(match):
        tag = Tag()
        tag.feed(match[0])
        if not update(tag.attrs):
            return match[0]
        return '<' + name + ' ' + ' '.join(
            key if value is None else f'{key}="{escape(value, quote=True)}"'
            for key, value in tag.attrs.items()
        ) + '>'
    return re.sub(r'<' + name + r'\b[^>]*>', replace, html)


def url(locale, page=""):
    prefix = LOCALES[locale][0]
    return BASE + "/" + (prefix + "/" if prefix else "") + page


def local_path(locale, page="index", suffix=".html"):
    return ROOT / LOCALES[locale][0] / (page + suffix)


def paragraph(text):
    return "<p>" + escape(text) + "</p>"


def section(title, content, identifier=None):
    attr = f' id="{identifier}"' if identifier else ""
    return f'<section class="section"{attr}><h2>{escape(title)}</h2>{content}</section>'


def figure(content, filename, caption, width=1208, height=903):
    return (
        '<figure class="workflow-figure">'
        f'<a href="/images/{filename}"><img src="/images/{filename}" '
        f'alt="{escape(caption, quote=True)}" width="{width}" height="{height}" '
        'loading="lazy" decoding="async"></a>'
        f'<figcaption>{escape(caption)}<span class="image-credit">{escape(content["credits"])} '
        '<a href="https://peach.blender.org/about/">Big Buck Bunny</a> · '
        '<a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a>'
        '</span></figcaption></figure>'
    )


def declarative_fact(text):
    """Strip a leading yes/no FAQ reply token when reusing a fact outside Q&A."""
    cleaned = re.sub(
        r'^(?:No|Nein|Non|Não|Tidak|لا|いいえ|아니요|不会|不會)[\.,،。]\s*',
        '',
        text.strip(),
    )
    if cleaned and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]
    return cleaned or text


def guide_cards(locale, content, exclude=None, featured=False):
    cards = []
    guides = [
        (BATCH, "batchTitle", "batchIntro"),
        (CONTACT, "contactTitle", "contactIntro"),
        (COVER, "coverTitle", "coverIntro"),
        (STEPS, "stepsGuideTitle", "stepsGuideIntro"),
        (ANIMATION, "animationTitle", "animationIntro"),
    ]
    if featured:
        guides.insert(0, guides.pop(2))
    for path, title, intro in guides:
        if path == exclude:
            continue
        cards.append(
            f'<a class="feature feature-link" href="{url(locale, path)}">'
            f'<strong>{escape(content[title])}</strong>{paragraph(content[intro])}'
            f'<span class="guide-action">{escape(content["readGuide"])}{icon("arrow", "directional")}</span></a>'
        )
    if exclude:
        cards.append(
            f'<a class="feature feature-link" href="{url(locale, "help")}">'
            f'<strong>{escape(content["helpLabel"])}</strong>{paragraph(content["helpDescription"])}</a>'
        )
    return '<div class="feature-grid two">' + "".join(cards) + "</div>"


def platform(content):
    return section(
        content["platformTitle"],
        '<div class="feature-grid two">'
        '<article class="feature"><h3>Mac</h3>' + paragraph(content["macBody"]) + '</article>'
        '<article class="feature"><h3>iPhone / iPad</h3>' + paragraph(content["iosBody"]) + '</article>'
        '</div>',
        "platforms",
    )


def delivery_workflows(content, sampling=True):
    note = '<p class="availability-note">' + escape(content['availability']) + '</p>'
    blocks = ''
    if sampling:
        blocks += section(content['samplingTitle'], note + paragraph(content['samplingBody']), 'frame-sampling')
    blocks += section(content['deliveryTitle'], ('' if sampling else note) + paragraph(content['deliveryBody']), 'frame-delivery')
    return blocks


def android_icon():
    return (
        '<svg class="store-icon android-mark" width="20" height="20" viewBox="0 0 24 24" '
        'fill="currentColor" aria-hidden="true">'
        '<path d="M17.6 9.48l1.84-3.18a.45.45 0 00-.16-.61.45.45 0 00-.61.16l-1.86 3.22'
        'A11.43 11.43 0 0012 8.1c-1.76 0-3.42.36-4.81.97L5.33 5.85a.45.45 0 00-.61-.16'
        '.45.45 0 00-.16.61L6.4 9.48C3.3 11.25 1.28 14.44 1 18h22c-.28-3.56-2.3-6.75-5.4-8.52z'
        'M7 15.25a1.25 1.25 0 110-2.5 1.25 1.25 0 010 2.5zm10 0a1.25 1.25 0 110-2.5 1.25 1.25 0 010 2.5z"/>'
        '</svg>'
    )


def download_action(copy):
    return (
        f'<a class="button primary" href="{STORE}">'
        '<img class="store-icon" src="/images/app-store-icon.svg" width="22" height="22" alt="">'
        + escape(copy['download']) + '</a>'
        f'<a class="button android-dl" href="{ANDROID_APK}">'
        + android_icon() + escape(copy['androidDownload']) + '</a>'
    )


def icon(name, class_name=''):
    paths = {
        'import': 'M2 6h7l2 2h11v12H2z M12 10v7m-3-3 3 3 3-3',
        'frames': 'M3 5h18v14H3z M8 5v14m8-14v14 M3 9h5m8 0h5M3 15h5m8 0h5',
        'export': 'M4 13v7h16v-7M12 16V3m-4 4 4-4 4 4',
        'devices': 'M2 4h16v11H2z M6 18h5 M17 9h5v12h-5z',
        'lock': 'M6 10h12v11H6z M8 10V7a4 4 0 0 1 8 0v3 M12 14v3',
        'check': 'M4 12l5 5L20 6',
        'arrow': 'M4 12h15m-6-6 6 6-6 6',
        'previous': 'M15 5l-7 7 7 7',
        'next': 'M9 5l7 7-7 7',
        'cover': 'M8 2v14a1 1 0 0 0 1 1h13 M2 7h13a1 1 0 0 1 1 1v14',
        'sheet': 'M3 4h18v16H3z M3 9h18 M9 9v11m6-11v11M3 14h18',
        'undo': 'M3 11h11a5 5 0 0 1 0 10h-3M3 11l5 5m-5-5 5-5',
        'history': 'M3 4h18v16H3z M7 4v7h9V4 M7 16h10',
    }
    return (f'<svg class="ui-icon {class_name}" width="24" height="24" viewBox="0 0 24 24" '
            f'fill="none" stroke="currentColor" stroke-width="1.55" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true"><path d="{paths[name]}"/></svg>')


def timecode(ms):
    return f'{ms // 60_000:02}:{ms // 1000 % 60:02}.{ms % 1000:03}'


def demo_image(frame, label, extra=''):
    return (f'<img src="/images/demo/{frame["file"]}" width="{frame["width"]}" height="{frame["height"]}" '
            f'alt="{escape(label, quote=True)}" loading="lazy" decoding="async"{extra}>')


def demo_credit(demo):
    return (escape(demo['demoCredit']) + '<span class="image-credit"><bdi dir="ltr">© 2008 Blender Foundation · '
            '<a href="https://peach.blender.org/about/">Big Buck Bunny</a> · '
            '<a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a></bdi></span>')


def compare_stage(demo, frames):
    timestamp = lambda i: timecode(frames[i]['ms'])
    frames_data = ','.join(str(frame['ms']) for frame in frames)
    figures = ''.join(
        f'<figure class="compare-frame {key}">{demo_image(frames[i], demo[key] + " · " + timestamp(i))}'
        f'<figcaption><span>{escape(demo[key])}</span><time dir="ltr">{timestamp(i)}</time></figcaption></figure>'
        for key, i in (('selected', 3), ('candidate', 4))
    )
    def step_button(key, step):
        return (f'<button type="button" data-step="{step}" aria-label="{escape(demo[key], quote=True)}">'
                + icon(key, 'directional') + '</button>')

    return (
        f'<section class="product-stage stage-try dark-surface" aria-labelledby="try-title" data-frames="{frames_data}">'
        f'<div class="stage-heading"><span>{escape(demo["openDemo"])}</span><span class="stage-device" dir="ltr">01 / 02</span></div>'
        f'<div class="compare-frames">{figures}</div>'
        '<div class="compare-controls js-only"><div class="range-row">' + step_button('previous', -1)
        + f'<input type="range" id="frame-range" min="0" max="8" value="4" '
        f'aria-label="{escape(demo["timeline"], quote=True)}" aria-valuetext="{timestamp(4)}">'
        + step_button('next', 1) + '</div>'
        '<div class="candidate-action">'
        f'<button class="studio-button" type="button" data-pick aria-pressed="false" '
        f'data-done="{escape(demo["chosen"], quote=True)}">{escape(demo["choose"])}</button>'
        '<output class="delta" dir="ltr" for="frame-range">+42 ms</output></div></div>'
        f'<p class="demo-caption">{demo_credit(demo)}</p></section>'
    )


def control_buttons(labels, attr):
    return ''.join(
        f'<button type="button" class="studio-button" data-{attr}="{index}" '
        f'aria-pressed="{str(index == 0).lower()}">{escape(label)}</button>'
        for index, label in enumerate(labels)
    )


def output_studio(locale, content, copy, sequence):
    demo = copy['demo']
    panels = []
    tabs = demo['tabs']

    def panel(index, identifier, media, title, body):
        panels.append(
            f'<section class="studio-panel" id="{identifier}" aria-labelledby="output-heading-{index}">'
            f'<div class="studio-media">{media}</div><div class="studio-copy"><h3 id="output-heading-{index}">'
            f'{escape(title)}</h3>{body}</div></section>'
        )

    cover = (
        '<figure class="crop-sample"><div class="crop-viewport">'
        + demo_image(sequence[4], demo['tabs'][0] + ' · Big Buck Bunny')
        + '<span class="crop-mask" aria-hidden="true"></span><span class="crop-line" aria-hidden="true"></span></div>'
        f'<figcaption>{demo_credit(demo)}</figcaption></figure>'
    )
    panel(0, 'cover-crop', cover, content['coverTitle'],
          paragraph(content['coverIntro']) + '<div class="control-group js-only">'
          + control_buttons([demo['original'], '16:9', '9:16', '1:1', '4:3'], 'crop')
          + '</div><p class="studio-spec">' + escape(demo['coverSpecs']) + '</p>'
          + f'<a href="{url(locale, COVER)}">{escape(content["readGuide"])}</a>')

    contact = figure(content, 'video-contact-sheet.webp', content['contactCaption'], 1550, 554)
    panel(1, 'contact-sheet', contact, copy['showcaseTitle'],
          paragraph(copy['showcaseBody']) + '<div class="control-group js-only">'
          + control_buttons(demo['sheetModes'], 'sheet') + '</div>'
          + ''.join(f'<p class="studio-spec" data-sheet-detail="{i}">{escape(detail)}</p>'
                    for i, detail in enumerate(demo['sheetDetails']))
          + f'<a href="{url(locale, CONTACT)}">{escape(content["readGuide"])}</a>')

    sequence_frames = ''.join(
        f'<button type="button" data-sequence="{index}" aria-pressed="{str(index == 0).lower()}" '
        f'aria-label="{escape(demo["timeline"], quote=True)} {timecode(frame["ms"])}">'
        + demo_image(frame, '', f' data-time="{timecode(frame["ms"])}"') + '</button>'
        for index, frame in enumerate(sequence)
    )
    playback = (
        '<figure class="animation-demo"><div class="sequence-preview">'
        + demo_image(sequence[0], demo['tabs'][2] + ' · Big Buck Bunny')
        + f'<time dir="ltr">{timecode(sequence[0]["ms"])}</time></div>'
        f'<div class="sequence-frames js-only">{sequence_frames}</div>'
        f'<figcaption>{demo_credit(demo)}</figcaption></figure>'
        + figure(content, 'mac-frame-animation.webp', content['animationCaption'], 1208, 896)
    )
    panel(2, 'frame-animation', playback, content['animationTitle'],
          paragraph(content['animationIntro'])
          + '<div class="control-group animation-controls js-only">'
          f'<button type="button" class="studio-button" data-play data-pause="{escape(demo["pause"], quote=True)}">'
          f'{escape(demo["play"])}</button>'
          f'<button type="button" class="studio-button" data-reverse aria-pressed="false">{escape(demo["reverse"])}</button>'
          f'<label>{escape(demo["duration"])} <select data-duration dir="ltr">'
          '<option value="250" dir="ltr">0.25 s</option><option value="500" selected dir="ltr">0.5 s</option>'
          '<option value="1000" dir="ltr">1 s</option></select></label></div>'
          + f'<p><strong>{escape(content["animationMotionQuestion"])}</strong> {escape(content["animationMotionAnswer"])}</p>'
          + f'<p class="studio-spec">{escape(content["animationAvailability"])}</p>'
          f'<a href="{url(locale, ANIMATION)}">{escape(content["readGuide"])}</a>')

    mac_examples = (
        '<div class="control-group js-only">' + control_buttons(demo['batchViews'], 'mac') + '</div>'
        f'<div data-mac-detail="0">{figure(content, "mac-batch-workspace.webp", content["workspaceCaption"], 1208, 903)}</div>'
        f'<div data-mac-detail="1">{figure(content, "mac-frame-review.webp", content["reviewCaption"], 1208, 868)}</div>'
    )
    panel(3, 'mac-output', mac_examples, content['batchTitle'],
          paragraph(content['samplingBody']) + paragraph(content['faq'][4][1])
          + f'<a href="{url(locale, BATCH)}">{escape(content["readGuide"])}</a>')
    tab_buttons = ''.join(
        f'<button type="button" id="output-tab-{index}" aria-controls="{identifier}">{escape(tab)}</button>'
        for index, (tab, identifier) in enumerate(zip(tabs, ('cover-crop', 'contact-sheet', 'frame-animation', 'mac-output')))
    )
    return (
        '<section class="home-band dark-surface" id="output-studio"><div class="home-inner">'
        '<div class="section-heading" data-reveal>'
        f'<h2 id="studio-title">{escape(demo["studio"])}</h2>{paragraph(demo["studioIntro"])}</div>'
        f'<div class="studio-tabs js-only" aria-labelledby="studio-title">{tab_buttons}</div>'
        + ''.join(panels) + '</div></section>'
    )


def image_credit(content):
    return (
        '<span class="image-credit">' + escape(content['credits'])
        + ' <a href="https://peach.blender.org/about/">Big Buck Bunny</a> · '
        '<a href="https://creativecommons.org/licenses/by/3.0/">CC BY 3.0</a></span>'
    )


def compare_frames(locale, content, examples=False):
    panels = []
    for device, key, label, slug, width, height, times in (
        ('iPhone / iPad', 'mobileReview', 'mobileLabel', 'iphone', 396, 860, '00:50.375 / 00:51.125'),
        ('Mac', 'macReview', 'macLabel', 'mac', 1280, 384, '00:50.375 / 00:50.417'),
    ):
        image = figure(content, f'review/{locale}-{slug}.webp', f'{content[label]} · {times}', width, height) if examples else ''
        anchor = ' id="source-frame-review"' if device == 'Mac' and not examples else ''
        panels.append(f'<div{anchor}><h3>' + device + '</h3>' + paragraph(content[key]) + image + '</div>')
    return section(content['compareTitle'], '<div class="comparison-examples">' + ''.join(panels) + '</div>', 'compare-frames')


def home_main(locale, content, copy, media):
    demo = copy['demo']
    first, second = map(escape, copy['title'])
    underline = ('<svg class="title-mark" viewBox="0 0 320 12" preserveAspectRatio="none" aria-hidden="true">'
                 '<path d="M3 9Q153-3 310 6M146 9Q221 4 282 9" pathLength="1"/></svg>')
    trust = ''.join(f'<li>{icon(symbol)}<span>{escape(label)}</span></li>' for symbol, label in (
        ('devices', 'Mac · iPhone · iPad · Android'), ('lock', demo['local']), ('check', demo['free'])
    ))
    try_steps = ''.join(
        f'<li data-try-step="{index}"><span class="try-number" aria-hidden="true">0{index + 1}</span>'
        f'{escape(label)}</li>' for index, label in enumerate(demo['steps'])
    )
    steps = ''.join(
        f'<li data-reveal style="--stagger:{index - 1}">'
        f'<div class="step-art">{icon(symbol)}<span class="step-number" aria-hidden="true">0{index}</span></div>'
        f'<h3>{escape(title)}</h3>{paragraph(body)}</li>'
        for index, (symbol, (title, body)) in enumerate(zip(('import', 'frames', 'export'), copy['steps']), 1)
    )
    scenarios = ''.join(
        f'<a href="{url(locale, path)}">{icon(symbol)}{escape(label)}{icon("arrow", "directional")}</a>'
        for symbol, label, path in zip(('cover', 'frames', 'sheet'), demo['scenes'], (COVER, STEPS, CONTACT))
    )
    capabilities = ''.join(
        f'<article class="feature bento-card" data-reveal style="--stagger:{index % 3}">'
        f'<div class="bento-art">{icon(symbol)}</div><h3>{escape(title)}</h3>{paragraph(body)}</article>'
        for index, (symbol, title, body) in enumerate((
            ('import', content['batchTitle'], content['batchIntro']),
            ('frames', content['reviewTitle'], content['macReview']),
            ('sheet', content['contactTitle'], content['contactIntro']),
            ('lock', demo['local'], declarative_fact(content['faq'][0][1])),
            ('undo', content['undoQuestion'], content['undoAnswer']),
            ('history', content['saveTitle'], content['saveBody']),
        ))
    )
    platforms = ''.join(
        f'<article data-reveal class="device-proof proof-{device}"><header><h3>{name}</h3>'
        f'{paragraph(content[review])}{paragraph(content[body])}</header>'
        + figure(content, f'review/{locale}-{device}.webp', f'{content[label]} · {times}', width, height)
        + '</article>'
        for device, name, review, body, label, width, height, times in (
            ('mac', 'Mac', 'macReview', 'macBody', 'macLabel', 1280, 384, '00:50.375 / 00:50.417'),
            ('iphone', 'iPhone / iPad', 'mobileReview', 'iosBody', 'mobileLabel', 396, 860, '00:50.375 / 00:51.125'),
        )
    )
    reel = demo['videoShowcase']
    video_band = (
        '<section class="home-band" id="video-showcase"><div class="home-inner">'
        '<div class="section-heading" data-reveal>'
        f'<p class="kicker">{escape(reel["kicker"])}</p>'
        f'<h2>{escape(reel["title"])}</h2>{paragraph(reel["intro"])}</div>'
        '<figure class="showcase-video-stage dark-surface" data-reveal>'
        '<div class="showcase-video-frame">'
        '<video muted loop playsinline preload="none" width="1280" height="720" '
        'poster="/images/demo/product-showcase-poster.webp" '
        f'aria-label="{escape(reel["title"], quote=True)}">'
        '<source src="/images/demo/product-showcase.webm" type="video/webm">'
        '<source src="/images/demo/product-showcase.mp4" type="video/mp4">'
        '</video></div>'
        '<figcaption class="showcase-video-bar">'
        f'<button type="button" class="studio-button js-only" data-reel-toggle aria-pressed="false" '
        f'data-play="{escape(reel["play"], quote=True)}" data-pause="{escape(reel["pause"], quote=True)}">'
        f'{escape(reel["play"])}</button>'
        f'<span class="demo-caption"><bdi>{escape(reel["note"])}</bdi></span>'
        '</figcaption></figure></div></section>'
    )
    sc = demo['showcaseStudio']
    sc_presets = control_buttons(sc['presets'], 'sc-preset')
    sc_chromes = control_buttons(sc['chromes'], 'sc-chrome')
    sc_layouts = control_buttons(sc['layouts'], 'sc-layout')
    sc_ratios = control_buttons(sc['ratios'], 'sc-ratio')
    playground_band = (
        '<section class="home-band tint-band" id="showcase-playground"><div class="home-inner">'
        '<div class="section-heading" data-reveal>'
        f'<p class="kicker">{escape(sc["kicker"])}</p>'
        f'<h2>{escape(sc["title"])}</h2>{paragraph(sc["intro"])}</div>'
        '<div class="sc-playground" data-reveal>'
        '<figure class="sc-canvas-wrap">'
        f'<canvas id="showcase-canvas" width="960" height="540" role="img" aria-label="{escape(sc["title"], quote=True)}"></canvas>'
        f'<figcaption class="demo-caption">{escape(sc["caption"])}</figcaption></figure>'
        '<div class="sc-controls js-only">'
        f'<div class="control-group">{sc_presets}</div>'
        f'<div class="control-group">{sc_chromes}</div>'
        f'<div class="control-group">{sc_layouts}</div>'
        f'<div class="control-group">{sc_ratios}</div>'
        '<div class="control-group">'
        f'<button type="button" class="studio-button" data-sc-badge aria-pressed="true">{escape(sc["badgeToggle"])}</button>'
        f'<button type="button" class="studio-button" data-sc-redact aria-pressed="false">{escape(sc["redactToggle"])}</button>'
        '</div></div></div></div></section>'
    )
    return (
        '<section class="home-duo home-inner"><div class="hero-copy">'
        f'<p class="kicker">{escape(copy["eyebrow"])}</p>'
        f'<h1><span>{first}</span><span>{second}{underline}</span></h1>'
        f'<p class="lead">{escape(content["heroIntro"])}</p><div class="actions">'
        + download_action(copy)
        + f'<a class="text-action" href="#try-it">{escape(demo["openDemo"])}{icon("arrow", "directional")}</a></div>'
        f'<ul class="trust-bar">{trust}</ul></div>'
        '<section class="try-copy" id="try-it" aria-labelledby="try-title">'
        '<div class="try-inner">'
        f'<p class="kicker">{escape(demo["openDemo"])}</p><h2 id="try-title" tabindex="-1">{escape(demo["tryTitle"])}</h2>'
        f'{paragraph(demo["tryIntro"])}<ol class="try-steps">{try_steps}</ol>'
        f'<a class="text-action" href="{url(locale, COVER)}#compare-frames">{escape(content["compareTitle"])}'
        + icon('arrow', 'directional') + '</a></div></section>'
        '<div class="duo-stage"><div class="stage-sticky">'
        '<figure class="product-stage stage-workspace dark-surface">'
        f'<div class="stage-heading">{icon("frames")}'
        f'<span>{escape(demo["workspace"])}</span><span class="stage-device" dir="ltr">macOS</span></div>'
        '<img class="hero-screenshot" src="/images/mac-batch-workspace.webp" width="1208" height="903" '
        f'alt="{escape(content["workspaceCaption"], quote=True)}" fetchpriority="high" decoding="async" loading="eager">'
        f'<figcaption>{escape(content["workspaceCaption"])}{image_credit(content)}'
        f'<a class="stage-jump js-only" href="#try-it">{escape(demo["openDemo"])}'
        + icon('arrow', 'directional') + '</a></figcaption></figure>'
        + compare_stage(demo, media['step'])
        + '</div></div></section>'
        '<section class="home-band tint-band" id="workflow"><div class="home-inner"><div class="section-heading" data-reveal>'
        f'<h2>{escape(copy["stepsTitle"])}</h2>{paragraph(copy["stepsIntro"])}</div>'
        f'<ol class="step-grid">{steps}</ol>'
        f'<p class="workflow-link"><a class="text-action" href="{url(locale, COVER)}#compare-frames">'
        f'{escape(content["compareTitle"])}{icon("arrow", "directional")}</a></p></div></section>'
        + video_band
        + playground_band
        + output_studio(locale, content, copy, media['sequence'])
        + '<div class="home-inner use-matrix home-band">'
        '<section id="use-cases"><div class="section-heading" data-reveal>'
        f'<h2>{escape(content["useTitle"])}</h2>{paragraph(content["useBody"])}</div>'
        f'<div class="scene-links">{scenarios}</div></section>'
        '<section id="mac-workflow"><div class="section-heading" data-reveal>'
        f'<p class="kicker">{escape(copy["platformKicker"])}</p>'
        f'<h2>{escape(content["workflowTitle"])}</h2>{paragraph(content["workflowIntro"])}</div>'
        f'<div class="bento">{capabilities}</div></section></div>'
        '<section class="home-band tint-band" id="platforms"><div class="home-inner">'
        f'<div class="section-heading" data-reveal><h2>{escape(content["platformTitle"])}</h2></div>'
        f'<div class="platform-proof">{platforms}</div><div class="technical"><details>'
        f'<summary>{escape(copy["detailsLabel"])}</summary>{delivery_workflows(content)}</details></div></div></section>'
        '<section class="home-inner home-band" id="workflow-guides"><div class="section-heading" data-reveal>'
        f'<p class="kicker">{escape(copy["guideKicker"])}</p><h2>{escape(content["guidesTitle"])}</h2></div>'
        + guide_cards(locale, content, featured=True) + '</section>'
        '<div class="home-band tint-band"><div class="home-inner">' + faq(content, copy['faqTitle']) + '</div></div>'
        '<div class="home-inner home-band closing-band"><section class="download-section dark-surface">'
        '<div class="download-copy"><img class="download-icon" src="/images/app-icon.png" width="72" height="72" alt="" loading="lazy">'
        f'<h2>{escape(copy["ctaTitle"])}</h2>{paragraph(copy["ctaBody"])}'
        '<div class="download-actions">' + download_action(copy) + '</div></div>'
        f'<figure class="store-qr"><img src="/images/app-store-qr.svg" width="132" height="132" alt="" loading="lazy">'
        f'<figcaption>{escape(demo["scan"])}</figcaption></figure></section></div>'
    )


PRIMARY_NAV_LABELS = {
    'en': 'Primary', 'zh-Hans': '主导航', 'zh-Hant': '主導覽', 'es-ES': 'Navegación principal',
    'id': 'Navigasi utama', 'it': 'Navigazione principale', 'ar-SA': 'التنقل الرئيسي',
    'ja': 'メインナビゲーション', 'ko': '주요 탐색', 'de-DE': 'Hauptnavigation',
    'fr-FR': 'Navigation principale', 'pt-BR': 'Navegação principal',
}
HOME_ARIA_LABELS = {
    'en': 'Dig It home', 'zh-Hans': 'Dig It 首页', 'zh-Hant': 'Dig It 首頁', 'es-ES': 'Inicio de Dig It',
    'id': 'Beranda Dig It', 'it': 'Home di Dig It', 'ar-SA': 'الصفحة الرئيسية لـ Dig It',
    'ja': 'Dig It ホーム', 'ko': 'Dig It 홈', 'de-DE': 'Dig It Startseite',
    'fr-FR': 'Accueil Dig It', 'pt-BR': 'Início do Dig It',
}
COVER_SCOPE_HEADINGS = {
    'en': 'Export selected covers', 'zh-Hans': '导出前核对封面与范围', 'zh-Hant': '匯出前核對封面與範圍',
    'es-ES': 'Comprueba el alcance antes de exportar', 'id': 'Periksa cakupan sebelum mengekspor',
    'it': 'Controlla l’ambito prima di esportare', 'ar-SA': 'راجع النطاق قبل التصدير',
    'ja': '書き出し前に範囲を確認', 'ko': '내보내기 전에 범위 확인',
    'de-DE': 'Auswahl vor dem Export prüfen', 'fr-FR': 'Vérifiez la portée avant d’exporter',
    'pt-BR': 'Confira o escopo antes de exportar',
}


def site_shell(html, locale, landing):
    """Keep generated pages, old guides and localized navigation on one visual shell."""
    if locale == 'zh-Hans':
        html = re.sub(r'(<html\b[^>]*\blang=")zh-CN(")', r'\1zh-Hans\2', html, count=1)
        html = html.replace('"inLanguage":"zh-CN"', '"inLanguage":"zh-Hans"')

    def remove_styles(match):
        tag = Tag()
        tag.feed(match[0])
        rel = tag.attrs.get('rel', '')
        if rel == 'stylesheet' and re.search(
            r'(?:^|/)style/(?:base|tokens)\.css(?:\?|$)', tag.attrs.get('href', '')
        ):
            return ''
        if rel in ('icon', 'apple-touch-icon', 'manifest'):
            return ''
        return match[0]
    html = re.sub(r'[ \t]*<link\b[^>]*>\n?', remove_styles, html)
    html = re.sub(r'\n[ \t]*\n+', '\n', html)
    head_links = (
        '  <link rel="icon" href="/favicon/favicon.ico">\n'
        '  <link rel="apple-touch-icon" href="/favicon/apple-touch-icon.png">\n'
        '  <link rel="manifest" href="/favicon/site.webmanifest">\n'
    )
    for filename in ('tokens.css', 'base.css'):
        digest = hashlib.sha256((ROOT / 'style' / filename).read_bytes()).hexdigest()[:12]
        head_links += f'  <link rel="stylesheet" href="/style/{filename}?v={digest}">\n'
    html = html.replace('</head>', head_links + '</head>')
    html = re.sub(r'<a class="skip-link"[^>]*>.*?</a>', '', html)
    html = re.sub(r'<svg class="liquid-defs"[^>]*>.*?</svg>', '', html)
    liquid_svg = (
        '<svg class="liquid-defs" aria-hidden="true" width="0" height="0" focusable="false">'
        '<defs><filter id="digit-liquid-glass" x="-5%" y="-15%" width="110%" height="130%" '
        'color-interpolation-filters="sRGB">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.015 0.04" numOctaves="2" seed="7" result="n"/>'
        '<feGaussianBlur in="n" stdDeviation="1.8" result="b"/>'
        '<feDisplacementMap in="SourceGraphic" in2="b" scale="6" xChannelSelector="R" yChannelSelector="G"/>'
        '</filter></defs></svg>'
    )
    html = re.sub(r'(<body[^>]*>)', lambda m: m[1] + liquid_svg + '<a class="skip-link" href="#main-content">'
                  + escape(landing[locale]['skip']) + '</a>', html, count=1)
    html = html.replace('<main>', '<main id="main-content">')

    # Localize header accessibility labels and normalize icon intrinsic dimensions / decorative alt text.
    brand_label = escape(HOME_ARIA_LABELS[locale], quote=True)
    nav_label = escape(PRIMARY_NAV_LABELS[locale], quote=True)
    lang_match = re.search(r'<label class="language-switch"><span>(.*?)</span>', html)
    lang_label = escape(unescape(lang_match[1]), quote=True) if lang_match else 'Language'

    def update_header_tag(match):
        raw = match[0]
        tag = Tag()
        tag.feed(raw)
        attrs = dict(tag.attrs)
        name = re.match(r'<(\w+)', raw)[1].lower()
        if name == 'a' and 'brand' in attrs.get('class', '').split():
            attrs['aria-label'] = unescape(brand_label)
            return '<a ' + ' '.join(f'{k}="{escape(v, quote=True)}"' for k, v in attrs.items()) + '>'
        if name == 'nav' and 'nav' in attrs.get('class', '').split():
            attrs['aria-label'] = unescape(nav_label)
            return '<nav ' + ' '.join(f'{k}="{escape(v, quote=True)}"' for k, v in attrs.items()) + '>'
        if name == 'select' and 'aria-label' in attrs:
            attrs['aria-label'] = unescape(lang_label)
            return '<select ' + ' '.join(f'{k}="{escape(v, quote=True)}"' for k, v in attrs.items()) + '>'
        if name == 'img':
            src = attrs.get('src', '')
            if src.endswith('app-icon.png') and 'download-icon' not in attrs.get('class', ''):
                attrs['src'] = '/images/app-icon.png'
                attrs['width'] = '40'
                attrs['height'] = '40'
                attrs['alt'] = ''
                return '<img ' + ' '.join(f'{k}="{escape(v, quote=True)}"' for k, v in attrs.items()) + '>'
            if 'store-icon' in attrs.get('class', '').split():
                attrs['src'] = '/images/app-store-icon.svg'
                attrs['width'] = '22'
                attrs['height'] = '22'
                attrs['alt'] = ''
                return '<img ' + ' '.join(f'{k}="{escape(v, quote=True)}"' for k, v in attrs.items()) + '>'
        return raw

    html = re.sub(r'<(?:a|nav|select|img)\b[^>]*>', update_header_tag, html)

    # Give the current navigation item a visible and semantic active state.
    canonical = None
    for tag_text in re.findall(r'<link\b[^>]*>', html):
        tag = Tag()
        tag.feed(tag_text)
        if tag.attrs.get('rel') == 'canonical':
            canonical = tag.attrs['href']
            break

    html = re.sub(r'<script src="/scripts/home\.js\?v=[a-f0-9]+" defer></script>\s*', '', html)
    if canonical is not None:
        page_path = canonical.removeprefix(BASE)
        if canonical == url(locale):
            digest = hashlib.sha256((ROOT / 'scripts/home.js').read_bytes()).hexdigest()[:12]
            html = html.replace('</head>', f'  <script src="/scripts/home.js?v={digest}" defer></script>\n</head>')
            html = re.sub(r'<a class="topbar-store"[^>]*>.*?</a>', '', html)
            html = html.replace('<span class="topbar-sentinel" aria-hidden="true"></span>', '')
            html = html.replace('<header class="topbar">', '<span class="topbar-sentinel" aria-hidden="true"></span>'
                                '<header class="topbar">', 1)
            label = escape(landing[locale]['download'], quote=True)
            html = html.replace('</header>', f'<a class="topbar-store" href="{STORE}" aria-label="{label}">'
                                '<img src="/images/app-store-icon.svg" width="18" height="18" alt="" loading="lazy">App Store</a></header>', 1)

        def navigation(match):
            def active(link):
                href = link.group(1)
                target = urljoin(canonical, href).removeprefix(BASE)
                return '<a href="' + href + '"' + (' aria-current="page"' if target == page_path else '') + '>'
            return re.sub(r'<a href="([^"]+)"(?: aria-current="page")?>', active, match[0])
        html = re.sub(r'<nav\b[^>]*class="nav"[^>]*>.*?</nav>', navigation, html, flags=re.S)
    return re.sub(r'[ \t]+\n', '\n', html)


def faq(content, title):
    return section(
        title,
        '<div class="faq-list">' + "".join(
            f'<details><summary>{escape(question)}</summary>{paragraph(answer)}</details>'
            for question, answer in content["faq"] + [[content['exportQuestion'], content['exportAnswer']]]
        ) + '</div>',
        "faq",
    )


def help_main(locale, content, original):
    introduction = re.search(r'<section\b.*?</section>', MAIN_RE.search(original).group(1), re.S).group(0)
    introduction = re.sub(r'<p class="lead">.*?</p>', f'<p class="lead">{escape(content["helpDescription"])}</p>', introduction, count=1, flags=re.S)
    introduction = rewrite_store_cta(introduction, "help")
    faq_title = {
        "en": "Frequently asked questions", "zh-Hans": "常见问题", "zh-Hant": "常見問題",
        "es-ES": "Preguntas frecuentes", "id": "Pertanyaan umum", "it": "Domande frequenti",
        "ar-SA": "الأسئلة الشائعة", "ja": "よくある質問", "ko": "자주 묻는 질문",
        "de-DE": "Häufige Fragen", "fr-FR": "Questions fréquentes", "pt-BR": "Perguntas frequentes",
    }[locale]
    commands = [
        "digit extract video.mp4 --output ./frames --mode balanced --json frames.json",
        "digit contact-sheet video.mp4 --output sheet.png --columns 4 --limit 40",
        "digit sample video.mp4 --output ./samples --every 10 --max 30 --json samples.json",
        "digit extract video.mp4 --output ./originals --resolution source --json originals.json",
        "digit preset-template --output workflow.json",
        "digit extract video.mp4 --output ./frames --preset workflow.json",
    ]
    cli = section(
        content["cliTitle"],
        '<p class="availability-note">' + escape(content["cliStatus"]) + '</p>'
        f'<a class="button compact" href="{url(locale, "support")}">{escape(content["cliHelp"])}</a>'
        '<div class="cli-code">' + "".join(f'<code dir="ltr">{escape(command)}</code>' for command in commands) + '</div>',
        "cli",
    )
    return (
        introduction + platform(content)
        + section(content['startTitle'], '<ol class="workflow-steps">' + ''.join('<li>' + escape(step) + '</li>' for step in content['startSteps']) + '</ol>', 'getting-started')
        + section(content['modeTitle'], '<ul>' + ''.join('<li>' + escape(item) + '</li>' for item in content['modeItems']) + '</ul>', 'extraction-modes')
        + section(content["guidesTitle"], guide_cards(locale, content), "workflow-guides")
        + delivery_workflows(content)
        + section(content['animationTitle'], paragraph(content['animationIntro'])
                  + '<p class="availability-note">' + escape(content['animationAvailability']) + '</p>'
                  + '<ol class="workflow-steps">' + ''.join('<li>' + escape(step) + '</li>' for step in content['animationSteps']) + '</ol>'
                  + paragraph(content['animationLimit'])
                  + f'<p><strong>{escape(content["animationMotionQuestion"])}</strong> {escape(content["animationMotionAnswer"])}</p>', 'frame-animation')
        + compare_frames(locale, content).replace('</section>', paragraph(content["exportScope"]) + '</section>', 1)
        + section(content["saveTitle"], paragraph(content["saveBody"]), "saved-projects")
        + section(content["contactLimitTitle"], paragraph(content["contactLimit"]), "contact-sheet-limit")
        + faq(content, faq_title) + cli
    )


def metadata(html, title=None, description=None):
    if title:
        html = re.sub(r'<title>.*?</title>', '<title>' + escape(title) + '</title>', html, flags=re.S)
    def update(attr):
        key = attr.get('name', attr.get('property'))
        if title and key in ('og:title', 'twitter:title'):
            attr['content'] = title
            return True
        if description and key in ('description', 'og:description', 'twitter:description'):
            attr['content'] = description
            return True
        return False
    return edit_tags(html, 'meta', update)


def app_schema(content):
    return {
        "@context": "https://schema.org", "@type": "SoftwareApplication", "@id": BASE + "/#app",
        "name": "Dig It: Video Keyframes", "alternateName": ["Dig It", "DigIt", "DigIt Video", "DigIt keyframes"],
        "description": content["homeDescription"], "applicationCategory": "MultimediaApplication",
        "operatingSystem": "iOS, iPadOS, macOS, Android", "url": BASE + "/", "downloadUrl": STORE,
        "installUrl": ANDROID_APK,
        "image": BASE + "/images/app-icon.png", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "featureList": [content['mobileLabel'] + ' (iPhone / iPad)', content['macLabel'] + ' (Mac)']
                       + [content[key] for key in ('batchTitle', 'coverTitle', 'contactTitle', 'animationTitle')],
    }


def update_schema(html, content, title=None, description=None, date=None):
    def replace(match):
        nodes = json.loads(match[1])
        if isinstance(nodes, dict): nodes = [nodes]
        for index, node in enumerate(nodes):
            if node.get("@type") == "SoftwareApplication":
                nodes[index] = app_schema(content)
            elif node.get("@type") in ("WebPage", "Article"):
                node["@id"] = node["url"] + "#page"
                node["about"] = {"@id": BASE + "/#app"}
                if title: node["name"] = title
                if description: node["description"] = description
                if date: node["dateModified"] = date
        return '<script type="application/ld+json">' + json.dumps(nodes, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + '</script>'
    return SCHEMA_RE.sub(replace, html)


def machine_links(html, locale, page=None):
    html = re.sub(r'\s*<link rel="describedby"[^>]*>', '', html)
    html = re.sub(r'\s*<link rel="alternate" type="text/markdown"[^>]*>', '', html)
    links = '\n  <link rel="describedby" href="/llms.txt">'
    if page:
        links += f'\n  <link rel="alternate" type="text/markdown" href="{url(locale, page + ".md")}">'
    return html.replace('</head>', links + '\n</head>')


def locale_navigation(html, locale, page):
    links = ''.join(
        f'<a href="{url(key, page)}" hreflang="{language}"' + (' aria-current="page"' if key == locale else '') + f'>{name}</a>'
        for key, (_, language, name) in LOCALES.items()
    )
    label_match = re.search(r'<label class="language-switch"><span>(.*?)</span>', html)
    label = label_match[1] if label_match else 'Language'
    nav = f'<nav class="locale-links" aria-label="{label}">{links}</nav>'
    old = re.search(r'<nav class="locale-links"[^>]*>.*?</nav>', html, re.S)
    if old:
        # Preserve the already localized accessible label.
        label = re.search(r'aria-label="([^"]*)"', old[0])[1]
        nav = nav.replace('aria-label="Language"', f'aria-label="{label}"')
        return html[:old.start()] + nav + html[old.end():]
    return html.replace('<footer class="footer">', nav + '<footer class="footer">')


def guide_page(locale, content, kind, template, date):
    is_batch = kind == BATCH
    is_animation = kind == ANIMATION
    prefix = "batch" if is_batch else "animation" if is_animation else "contact"
    title, intro = content[prefix + "Title"], content[prefix + "Intro"]
    steps = '<ol class="workflow-steps">' + ''.join('<li>' + escape(step) + '</li>' for step in content[prefix + "Steps"]) + '</ol>'
    action = (
        f'<div class="actions"><a class="button primary" href="{escape(page_store_url(kind), quote=True)}">'
        '<img class="store-icon" src="/images/app-store-icon.svg" alt="">App Store</a>'
        f'<a class="button android-dl" href="{ANDROID_APK}">{android_icon()}Android APK</a>'
        f'<a class="button" href="{url(locale, "help")}">{escape(content["helpLabel"])}</a></div>'
    )
    intro_section = (
        '<section class="section"><p class="article-meta">' + escape(content["guideLabel"]) + '</p>'
        f'<h1>{escape(title)}</h1><p class="lead">{escape(intro)}</p>{action}'
        f'<p class="updated">{escape(content["updatedLabel"])}: <time datetime="{date}">{date}</time></p></section>'
    )
    if is_animation:
        intro_section = intro_section.replace(
            '</section>',
            '<p class="availability-note">' + escape(content['animationAvailability']) + '</p></section>',
            1,
        )
        body = (
            section(content['startTitle'], steps, 'steps')
            + section(content['animationLimitTitle'], paragraph(content['animationLimit'])
                      + figure(content, 'mac-frame-animation.webp', content['animationCaption'], 1208, 896), 'limits')
            + section(content['animationMotionQuestion'], paragraph(content['animationMotionAnswer']), 'motion-and-audio')
        )
    elif is_batch:
        body = (
            section(content['startTitle'], steps, "steps")
            + section(content["batchOutputTitle"], paragraph(content["batchOutput"])
                      + figure(content, "mac-batch-workspace.webp", content["workspaceCaption"], 1208, 903), "batch-exports")
            + section(content["batchReviewTitle"], paragraph(content["macReview"])
                      + figure(content, "mac-frame-review.webp", content["reviewCaption"], 1208, 868), "review")
        )
    else:
        body = (
            section(content['startTitle'], steps, "steps")
            + section(content["contactLimitTitle"], paragraph(content["exportScope"]) + paragraph(content["contactLimit"])
                      + figure(content, "video-contact-sheet.webp", content["contactCaption"], 1550, 554), "limits")
            + section(content["contactUseTitle"], paragraph(content["contactUse"]), "use-the-results")
        )
    body += delivery_workflows(content, sampling=is_batch) + platform(content) + section(content["saveTitle"], paragraph(content["saveBody"]), "saved-projects")
    body += section(content["related"], guide_cards(locale, content, exclude=kind) + f'<p><a href="{url(locale, kind + ".md")}">{escape(content["markdownLabel"])}</a></p>', "related-guides")
    html = MAIN_RE.sub(lambda _: '<main>' + intro_section + body + '</main>', template)
    html = metadata(html, title + ' | Dig It', intro)
    def update_link(attr):
        if attr.get('rel') == 'canonical':
            attr['href'] = url(locale, kind)
            return True
        if attr.get('rel') == 'alternate' and attr.get('hreflang'):
            target_locale = next((key for key, (_, lang, _) in LOCALES.items() if lang == attr['hreflang']), 'en')
            attr['href'] = url(target_locale, kind)
            return True
        return False
    def update_meta(attr):
        if attr.get('property') == 'og:url':
            attr['content'] = url(locale, kind)
            return True
        return False
    html = edit_tags(html, 'link', update_link)
    html = edit_tags(html, 'meta', update_meta)
    def rewrite_option(match):
        attrs_text, label = match[1], match[2]
        selected = ' selected' if re.search(r'\bselected\b', attrs_text) else ''
        target_key = next(key for key, (_, _, name) in LOCALES.items() if name == unescape(label))
        return f'<option value="{url(target_key, kind)}"{selected}>{label}</option>'
    html = re.sub(r'<option\b([^>]*)>(.*?)</option>', rewrite_option, html)
    def rewrite_schema(match):
        published = date
        existing_path = local_path(locale, kind)
        if existing_path.exists():
            existing = SCHEMA_RE.search(existing_path.read_text(encoding='utf-8'))
            if existing:
                nodes = json.loads(existing[1])
                for node in nodes:
                    if node.get('@type') == 'WebPage' and node.get('url') == url(locale, kind):
                        published = node.get('datePublished', date)
        page = {
            '@context': 'https://schema.org', '@type': 'WebPage', '@id': url(locale, kind) + '#page',
            'name': title + ' | Dig It', 'description': intro, 'url': url(locale, kind),
            'inLanguage': LOCALES[locale][1], 'datePublished': published, 'dateModified': date,
            'about': {'@id': BASE + '/#app'},
            'isPartOf': {'@type': 'WebSite', '@id': BASE + '/#website', 'name': 'Dig It', 'url': BASE + '/'},
        }
        return '<script type="application/ld+json">' + json.dumps([app_schema(content), page], ensure_ascii=False, separators=(',', ':')) + '</script>'
    html = SCHEMA_RE.sub(rewrite_schema, html)
    html = machine_links(html, locale, kind)
    return locale_navigation(html, locale, kind)


def still_guide(locale, content, kind, original, date):
    """Refresh existing cover/steps URLs without discarding their localized advice."""
    prefix = 'cover' if kind == COVER else 'stepsGuide'
    title, intro = content[prefix + 'Title'], content[prefix + 'Intro']
    html = BLOCK_RE.sub('', original)
    html = re.sub(r'<p class="article-meta">.*?</p>', lambda _: '<p class="article-meta">'
                  + escape(content['guideLabel']) + '</p>', html, count=1, flags=re.S)
    html = re.sub(r'<h1>.*?</h1>', lambda _: '<h1>' + escape(title) + '</h1>', html, count=1, flags=re.S)
    html = re.sub(r'<p class="lead">.*?</p>', lambda _: '<p class="lead">' + escape(intro) + '</p>', html, count=1, flags=re.S)
    html = rewrite_store_cta(html, kind)
    article = re.search(r'<section class="section article-body">(.*?)</section>', html, re.S)
    if article is None:
        raise ValueError(f'Missing original guide body: {locale}/{kind}')
    # Replace the final article heading + paragraph cleanly (avoids stale "Support" headings or duplicated lead copy).
    final_heading = COVER_SCOPE_HEADINGS[locale] if kind == COVER else content['saveTitle']
    final_body = content['exportScope'] if kind == COVER else content['saveBody']
    body, replacements = re.subn(
        r'<h2>[^<]*</h2>\s*<p>[^<]*</p>\s*$',
        lambda _: f'<h2>{escape(final_heading)}</h2>{paragraph(final_body)}',
        article[1],
    )
    if replacements != 1:
        raise ValueError(f'Unexpected final guide block: {locale}/{kind}')
    html = html[:article.start(1)] + body + html[article.end(1):]
    related = (
        START + (compare_frames(locale, content, examples=True) if kind == COVER else '')
        + section(content['useTitle'], paragraph(content['useBody']), 'practical-uses')
        + section(content['deliveryTitle'], paragraph(content['deliveryBody']), 'frame-delivery')
        + section(content['exportQuestion'], paragraph(content['exportAnswer']), 'export-formats')
        + section(content['related'], guide_cards(locale, content, exclude=kind), 'related-workflows') + END
    )
    html = html.replace('</main>', related + '</main>')
    html = metadata(html, title + ' | Dig It', intro)
    html = update_schema(html, content, title + ' | Dig It', intro, date)
    return locale_navigation(machine_links(html, locale, kind), locale, kind)


class Markdown(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.numbered = []
        self.in_code = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag in ('h1', 'h2', 'h3'):
            self.parts.append('\n\n' + '#' * int(tag[1]) + ' ')
        elif tag == 'summary': self.parts.append('\n\n### ')
        elif tag in ('p', 'div', 'section', 'figure', 'figcaption'): self.parts.append('\n\n')
        elif tag == 'ol': self.numbered.append(0)
        elif tag == 'li':
            if self.numbered:
                self.numbered[-1] += 1
                self.parts.append(f'\n{self.numbered[-1]}. ')
            else: self.parts.append('\n- ')
        elif tag == 'a':
            pass
        elif tag == 'img' and attr.get('alt') and not attr.get('src', '').endswith('app-store-icon.svg'):
            self.parts.append('![' + attr.get('alt', '') + '](' + urljoin(self.canonical, attr['src']) + ')')
        elif tag == 'span' and attr.get('class') == 'image-credit':
            self.parts.append('\n\n')
        elif tag == 'code':
            self.parts.append('\n\n```sh\n')
            self.in_code = True
        if tag == 'a': self.links.append((urljoin(self.canonical, attr.get('href', '')), len(self.parts), attr.get('class', '')))

    def handle_endtag(self, tag):
        if tag == 'a':
            href, start, classes = self.links.pop()
            label = re.sub(r'\s+', ' ', ''.join(self.parts[start:])).strip()
            self.parts[start:] = ['[' + label + '](' + href + ')']
            if 'feature' in classes or 'button' in classes: self.parts.append('\n\n')
        elif tag == 'code':
            self.parts.append('\n```\n')
            self.in_code = False
        elif tag == 'ol': self.numbered.pop()
        elif tag in ('h1', 'h2', 'h3', 'p', 'section', 'li', 'figcaption', 'summary'): self.parts.append('\n')

    def handle_data(self, data):
        self.parts.append(data)

    def render(self, html, canonical):
        self.canonical = canonical
        self.links = []
        self.feed(MAIN_RE.search(html)[1])
        text = re.sub(r'\n{3,}', '\n\n', ''.join(self.parts)).strip()
        return f'Canonical page: {canonical}\n\n{text}\n'


def build(date):
    content = product_content()
    landing = json.loads((ROOT / 'tools/landing-copy.json').read_text(encoding='utf-8'))
    media = json.loads((ROOT / 'tools/demo-media.json').read_text())
    assert set(content) == set(LOCALES), 'Every locale needs translated content'
    assert set(landing) == set(LOCALES), 'Every locale needs landing-page translations'
    expected = set(content['en'])
    for locale, copy in content.items():
        assert set(copy) == expected, f'Incomplete translations: {locale}'
        home_path = local_path(locale)
        home = home_path.read_text(encoding='utf-8')
        body = home_main(locale, copy, landing[locale], media)
        home = MAIN_RE.sub(lambda _: '<main>' + body + '</main>', home)
        home = home.replace('<body>', '<body class="home">')
        home = metadata(home, copy['homeTitle'], copy['homeDescription'])
        home = update_schema(home, copy, copy['homeTitle'], copy['homeDescription'], date)
        OUTPUTS[home_path] = locale_navigation(machine_links(home, locale), locale, '')

        help_path = local_path(locale, 'help')
        help_html = help_path.read_text(encoding='utf-8')
        help_html = MAIN_RE.sub(lambda _: '<main>' + help_main(locale, copy, help_html) + '</main>', help_html)
        help_html = metadata(help_html, description=copy['helpDescription'])
        help_html = update_schema(help_html, copy, description=copy['helpDescription'], date=date)
        help_html = machine_links(help_html, locale, 'help')
        OUTPUTS[help_path] = locale_navigation(help_html, locale, 'help')

        template = local_path(locale, 'extract-keyframes-from-video').read_text(encoding='utf-8')
        for kind in (BATCH, CONTACT, ANIMATION):
            html = guide_page(locale, copy, kind, template, date)
            OUTPUTS[local_path(locale, kind)] = html
            OUTPUTS[local_path(locale, kind, '.md')] = Markdown().render(html, url(locale, kind))
        OUTPUTS[local_path(locale, 'help', '.md')] = Markdown().render(help_html, url(locale, 'help'))

        for name in ('extract-keyframes-from-video', COVER, STEPS):
            path = local_path(locale, name)
            html = path.read_text(encoding='utf-8')
            if name in (COVER, STEPS):
                html = still_guide(locale, copy, name, html, date)
                OUTPUTS[path] = html
                OUTPUTS[local_path(locale, name, '.md')] = Markdown().render(html, url(locale, name))
                continue
            html = re.sub(r'<p class="article-meta">.*?</p>', lambda _: '<p class="article-meta">' + escape(copy['guideLabel']) + '</p>', html, count=1, flags=re.S)
            html = rewrite_store_cta(html, 'extract-keyframes-from-video')
            if locale != 'en':
                h1_m = re.search(r'<h1>(.*?)</h1>', html, re.S)
                lead_m = re.search(r'<p class="lead">(.*?)</p>', html, re.S)
                art_m = re.search(r'<section class="section article-body">(.*?)</section>', html, re.S)
                if h1_m and lead_m and art_m:
                    art_body = art_m[1]
                    dup_prefix = f'<h2>{h1_m[1]}</h2><p>{lead_m[1]}</p>'
                    if art_body.startswith(dup_prefix):
                        steps_html = f'<h2>{escape(copy["startTitle"])}</h2><ol class="workflow-steps">' + ''.join(
                            '<li>' + escape(s) + '</li>' for s in copy['startSteps']
                        ) + '</ol>'
                        art_body = steps_html + art_body[len(dup_prefix):]
                        html = html[:art_m.start(1)] + art_body + html[art_m.end(1):]
            related = START + section(copy['related'], guide_cards(locale, copy), 'related-workflows') + END
            html = BLOCK_RE.sub('', html).replace('</main>', related + '</main>')
            OUTPUTS[path] = locale_navigation(machine_links(update_schema(html, copy, date=date), locale), locale, 'extract-keyframes-from-video')

    for path in ROOT.rglob('*.html'):
        if 'tools' in path.relative_to(ROOT).parts:
            continue
        if path in OUTPUTS:
            continue
        locale = next((key for key, (prefix, _, _) in LOCALES.items() if prefix and path.parent.name == prefix), 'en')
        original = path.read_text(encoding='utf-8')
        if SCHEMA_RE.search(original):
            updated = machine_links(update_schema(original, content[locale]), locale)
            if path.stem in ('support', 'privacy-policy'):
                updated = locale_navigation(updated, locale, path.stem)
            OUTPUTS[path] = updated
        elif path.name == '404.html':
            OUTPUTS[path] = original

    OUTPUTS[ROOT / 'structured-data.json'] = json.dumps(app_schema(content['en']), ensure_ascii=False, indent=2) + '\n'
    llms = [
        '# Dig It: Video Keyframes',
        '> Official documentation for Dig It (DigIt), a local video-to-stills app for macOS, iPhone and iPad.',
        '', '## Product and practical uses', content['en']['workflowIntro'], content['en']['useBody'],
        '', '## Platform support', '### Mac', content['en']['macBody'], content['en']['samplingBody'],
        '### iPhone and iPad', content['en']['iosBody'],
        '', '## Choosing a video cover', '### Compare two extracted images on iPhone or iPad',
        content['en']['mobileReview'], '### Step through the original on Mac', content['en']['macReview'],
        '### Selection, time range and undo', content['en']['exportScope'], content['en']['undoAnswer'],
        '', '## Image formats and overview limits', content['en']['exportAnswer'],
        '', '## Selected-frame MP4 and GIF', content['en']['animationIntro'],
        content['en']['animationLimit'], content['en']['animationAvailability'],
        '### Motion and audio', content['en']['animationMotionAnswer'],
        '', '## Source resolution', content['en']['faq'][4][1],
        '', '## Saved projects', content['en']['saveBody'],
        '', '## Local video processing', declarative_fact(content['en']['faq'][0][1]),
        '', '## Pricing and version requirements', content['en']['faq'][2][1], content['en']['availability'],
        '', '## Separate CLI and automation', content['en']['cliStatus'],
        f'See {BASE}/help.md#cli for command examples.',
        'MCP integration is not provided.',
        '', '## Official documentation',
        f'- [Help and product facts]({BASE}/help.md): Platform differences, local processing, saved projects, limits and CLI availability.',
        f'- [Batch extract video frames on Mac]({BASE}/{BATCH}.md): Queue files or folders, choose presets, review and export.',
        f'- [Create a video contact sheet]({BASE}/{CONTACT}.md): PNG overviews (up to 40 frames) and printable paginated PDF sheets (up to 120 frames).',
        f'- [Crop a PNG/JPEG cover from video]({BASE}/{COVER}.md): Pick one still, adjust the crop and optionally limit JPEG size.',
        f'- [Turn video into tutorial step images]({BASE}/{STEPS}.md): Review extracted moments and export PNGs for notes or presentations.',
        f'- [Make GIF or MP4 from selected video frames]({BASE}/{ANIMATION}.md): 2–60 stills, timing, reverse order, dimensions, looping and limitations. Requires 1.4.5 or later.',
        f'- [App Store download]({STORE}): Official pricing and device compatibility.',
        f'- [Android APK download]({ANDROID_APK}): Signed Android installer package (Android 8.0+, 1.4.8+).',
        f'- [Support]({BASE}/support): Contact the developer, including questions about the separate CLI.',
        f'- [Privacy policy]({BASE}/privacy-policy): The published privacy policy.',
        '', '## Localized documentation',
    ]
    llms.extend(f'- [{name}]({url(locale, "help.md")}): Localized help and links to workflow guides.' for locale, (_, _, name) in LOCALES.items())
    OUTPUTS[ROOT / 'llms.txt'] = '\n'.join(llms) + '\n'

    namespace = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', namespace)
    sitemap = ET.parse(ROOT / 'sitemap.xml').getroot()
    records = {node.find(f'{{{namespace}}}loc').text: node for node in sitemap}
    for locale in LOCALES:
        for page in ('', 'help', 'extract-keyframes-from-video', 'video-cover-image-from-video', 'turn-video-into-step-images', BATCH, CONTACT, ANIMATION):
            location = url(locale, page)
            if location not in records:
                node = ET.SubElement(sitemap, f'{{{namespace}}}url')
                ET.SubElement(node, f'{{{namespace}}}loc').text = location
                records[location] = node
            node = records[location]
            lastmod = node.find(f'{{{namespace}}}lastmod')
            if lastmod is None: lastmod = ET.SubElement(node, f'{{{namespace}}}lastmod')
            lastmod.text = date
    ET.indent(sitemap, space='  ')
    OUTPUTS[ROOT / 'sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(sitemap, encoding='unicode') + '\n'
    for path, value in list(OUTPUTS.items()):
        if path.suffix == '.html':
            value = site_shell(value, locale_for_path(path), landing)
            head, body = value.split('</head>', 1)
            # Same-origin links work on production and on local/staging previews.
            body = body.replace('href="' + BASE + '/', 'href="/')
            body = body.replace('value="' + BASE + '/', 'value="/')
            OUTPUTS[path] = head + '</head>' + body


def locale_for_path(path):
    return next((key for key, (prefix, _, _) in LOCALES.items()
                 if prefix and path.parent.name == prefix), 'en')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--date', default=None, help='Date of this content update')
    parser.add_argument('--check', action='store_true', help='Check generated files without writing')
    args = parser.parse_args()
    date = args.date
    if date is None:
        m = re.search(r'<lastmod>([^<]+)</lastmod>', (ROOT / 'sitemap.xml').read_text(encoding='utf-8'))
        date = m[1] if m else '2026-12-06'
    build(date)
    differences = [str(path.relative_to(ROOT)) for path, value in OUTPUTS.items() if not path.exists() or path.read_text(encoding='utf-8') != value]
    if args.check:
        if differences:
            raise SystemExit('Outdated generated files: ' + ', '.join(differences))
        print(f'Generated content is current ({len(OUTPUTS)} files).')
        return
    for path, value in OUTPUTS.items():
        path.write_text(value, encoding='utf-8')
    print(f'Updated {len(OUTPUTS)} files in {len(LOCALES)} languages.')


if __name__ == '__main__':
    main()

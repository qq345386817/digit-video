#!/usr/bin/env python3
"""Regenerate the homepage's truthful video frames and offline App Store QR."""

import argparse
import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
STORE = 'https://apps.apple.com/app/id6508171056'
STEP_TIMES = [50250, 50292, 50333, 50375, 50417, 50458, 50500, 50542, 50583]
SEQUENCE_TARGETS = [3460, 7420, 11330, 15250, 18750, 25750]


def qr_svg():
    import qrcode

    code = qrcode.QRCode(border=4, error_correction=qrcode.constants.ERROR_CORRECT_M)
    code.add_data(STORE)
    code.make()
    size = len(code.get_matrix())
    strokes = []
    for y, row in enumerate(code.get_matrix()):
        start = None
        for x, dark in enumerate([*row, False]):
            if dark and start is None:
                start = x
            elif not dark and start is not None:
                strokes.append(f'M{start} {y + .5:g}h{x - start}')
                start = None
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
            'shape-rendering="crispEdges">'
            f'<path fill="#fff" d="M0 0h{size}v{size}H0z"/>'
            f'<path fill="none" stroke="#000" d="{"".join(strokes)}"/></svg>\n')


def extract(video, pts, name, targets, width, height, quality, budget):
    indexes = [min(range(len(pts)), key=lambda index: abs(pts[index] - t)) for t in targets]
    assert indexes == sorted(set(indexes))
    if name == 'step':
        assert indexes == list(range(indexes[0], indexes[0] + 9))
        assert [pts[index] for index in indexes] == STEP_TIMES
    images = ROOT / 'images/demo'
    images.mkdir(parents=True, exist_ok=True)
    select = '+'.join(f'eq(n,{index})' for index in indexes)
    subprocess.run([
        'ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(video),
        '-vf', f"select='{select}',scale={width}:{height}:flags=lanczos",
        '-fps_mode', 'passthrough', '-frames:v', str(len(indexes)), '-c:v', 'libwebp',
        '-compression_level', '6', '-quality', str(quality), str(images / f'{name}-%02d.webp'),
    ], check=True)
    entries = []
    for number, index in enumerate(indexes, 1):
        filename = f'{name}-{number:02d}.webp'
        entries.append(dict(file=filename, ms=pts[index], width=width, height=height,
                            bytes=(images / filename).stat().st_size))
    assert sum(frame['bytes'] for frame in entries) < budget, (name, entries)
    return entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path, nargs='?', default=ROOT.parent / 'Big Bunny.mp4')
    parser.add_argument('--skip-qr', action='store_true', help='Keep the existing App Store QR SVG')
    args = parser.parse_args()
    probe = subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'frame=best_effort_timestamp_time', '-of', 'json', str(args.video),
    ])
    pts = [round(float(frame['best_effort_timestamp_time']) * 1000)
           for frame in json.loads(probe)['frames']]
    manifest = {
        'step': extract(args.video, pts, 'step', STEP_TIMES, 640, 360, 60, 240_000),
        'sequence': extract(args.video, pts, 'seq', SEQUENCE_TARGETS, 640, 360, 60, 140_000),
    }
    qr_path = ROOT / 'images/app-store-qr.svg'
    if args.skip_qr:
        qr = qr_path.read_text()
    else:
        qr = qr_svg()
        qr_path.write_text(qr)
    assert len(qr) < 3000
    (ROOT / 'tools/demo-media.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print({name: sum(frame['bytes'] for frame in frames) for name, frames in manifest.items()},
          f'QR: {len(qr)} bytes')


if __name__ == '__main__':
    main()

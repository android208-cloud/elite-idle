"""Build a carefully redrawn 0–9 display font from the supplied dial photo.

The source letters are only ~20 pixels high. These hand-adjusted Bézier paths
follow the observed widths, counter shapes and terminals rather than retaining
photographic pixel stair-stepping. This is an unofficial visual reconstruction.

Run: python -m pip install -r requirements.txt && python build_font.py
"""
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
UPM = 1000

# Every path uses the same 720-unit cap height. Outer and inner contours have
# opposite directions, so both TrueType and SVG render the counters correctly.
# Shapes were redrawn against reference.png: the thin capsule 0, hooked 1,
# broad open 4, angular 5, straight-topped 7 and narrow double-bowl 8 are
# distinctive features of the lettering used around the 24-hour track.
# SVG path geometry is also the editable source of the finished TTF.
DIGITS = {
    '0': (264, '''M132 720 C49 720 10 673 10 590 L10 130 C10 47 49 0 132 0 C215 0 254 47 254 130 L254 590 C254 673 215 720 132 720 Z
        M132 638 C160 638 171 620 171 585 L171 135 C171 99 160 82 132 82 C104 82 93 99 93 135 L93 585 C93 620 104 638 132 638 Z'''),
    '1': (183, '''M0 601 L98 720 L183 720 L183 0 L89 0 L89 590 L0 526 Z'''),
    '2': (300, '''M11 550 L11 572 C11 668 58 720 150 720 C243 720 290 668 290 575 C290 495 266 436 205 344 L95 90 L299 90 L299 0 L0 0 L0 94 L133 388 C186 484 200 520 200 569 C200 614 184 637 150 637 C116 637 100 614 100 568 L100 550 Z'''),
    '3': (291, '''M10 548 L10 568 C10 669 56 720 145 720 C239 720 283 671 283 569 L283 480 C283 423 265 389 224 360 C266 331 286 291 286 232 L286 151 C286 48 238 0 145 0 C53 0 5 48 5 150 L5 186 L94 186 L94 147 C94 103 110 83 145 83 C180 83 198 104 198 148 L198 240 C198 292 181 314 137 314 L112 314 L112 399 L137 399 C180 399 198 421 198 470 L198 566 C198 614 181 638 145 638 C110 638 98 612 98 566 L98 548 Z'''),
    '4': (333, '''M174 720 L303 720 L303 255 L333 255 L333 171 L303 171 L303 0 L215 0 L215 171 L0 171 L0 260 Z
        M215 255 L215 614 L100 255 Z'''),
    '5': (292, '''M10 720 L290 720 L290 629 L99 629 L99 434 C116 454 152 471 190 471 C259 471 290 430 290 354 L290 150 C290 49 244 0 146 0 C50 0 3 48 3 148 L3 189 L92 189 L92 149 C92 103 107 83 146 83 C184 83 201 105 201 150 L201 339 C201 376 186 392 154 392 C124 392 109 377 98 357 L10 357 Z'''),
    '6': (291, '''M145 720 C238 720 284 669 284 575 L284 534 L197 534 L197 575 C197 618 179 638 145 638 C110 638 94 618 94 575 L94 408 C115 432 140 443 169 443 C247 443 284 392 284 300 L284 147 C284 48 237 0 145 0 C51 0 7 48 7 147 L7 575 C7 670 54 720 145 720 Z
        M145 360 C110 360 94 339 94 299 L94 147 C94 102 110 82 145 82 C180 82 197 102 197 147 L197 299 C197 339 180 360 145 360 Z'''),
    '7': (286, '''M0 720 L286 720 L286 623 L119 0 L21 0 L189 630 L0 630 Z'''),
    '8': (290, '''M145 720 C237 720 281 671 281 577 L281 494 C281 434 264 392 225 359 C265 326 286 282 286 224 L286 143 C286 49 239 0 144 0 C49 0 3 49 3 143 L3 224 C3 282 22 325 63 359 C25 391 8 433 8 494 L8 577 C8 671 53 720 145 720 Z
        M145 637 C112 637 95 617 95 573 L95 493 C95 452 111 429 145 429 C177 429 194 452 194 493 L194 573 C194 617 177 637 145 637 Z
        M145 288 C111 288 93 263 93 221 L93 145 C93 102 111 82 145 82 C179 82 197 102 197 145 L197 221 C197 263 179 288 145 288 Z'''),
    '9': (294, '''M145 720 C52 720 7 669 7 573 L7 423 C7 330 50 281 139 281 C164 281 185 287 207 299 L207 144 C207 101 190 82 156 82 C122 82 105 101 105 143 L105 170 L17 170 L17 144 C17 48 64 0 156 0 C251 0 294 50 294 145 L294 573 C294 670 247 720 145 720 Z
        M145 638 C179 638 207 620 207 574 L207 424 C207 383 180 363 145 363 C111 363 94 383 94 424 L94 574 C94 618 111 638 145 638 Z'''),
}


def build_font():
    order = ['.notdef', 'space'] + [f'uni{ord(c):04X}' for c in DIGITS]
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({32: 'space', **{ord(c): f'uni{ord(c):04X}' for c in DIGITS}})
    glyf, metrics = {}, {}
    for name in ('.notdef', 'space'):
        glyf[name] = TTGlyphPen(None).glyph()
        metrics[name] = (350, 0)
    for digit, (width, path) in DIGITS.items():
        pen = TTGlyphPen(None)
        parse_path(path, Cu2QuPen(pen, max_err=1))
        glyph = f'uni{ord(digit):04X}'
        glyf[glyph] = pen.glyph()
        # Tight optical spacing for adjacent dial digits: 40 units on each side.
        # Spaces between separate hour labels remain controlled by 'space'.
        metrics[glyph] = (width + 80, 40)
    fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable({
        'familyName': 'Dial Numerals Trace',
        'styleName': 'Regular',
        'uniqueFontIdentifier': 'Dial Numerals Trace 1.2',
        'fullName': 'Dial Numerals Trace',
        'psName': 'DialNumeralsTrace-Regular',
        'version': 'Version 1.2',
        'copyright': 'Unofficial visual reconstruction from the user-supplied dial photograph.',
    })
    fb.setupOS2(sTypoAscender=800, sTypoDescender=-200,
                usWinAscent=800, usWinDescent=200, sCapHeight=720,
                usWeightClass=400)
    fb.setupPost()
    fb.setupMaxp()
    fb.save(str(HERE / 'DialNumeralsTrace-Regular.ttf'))


def build_specimens():
    # Editable scale-independent paths, useful even without installing the TTF.
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="760" viewBox="0 0 1180 760">',
            '<rect width="1180" height="760" fill="#212121"/>',
            '<text x="60" y="75" fill="#eda428" font-family="sans-serif" font-size="25" letter-spacing="3">DIAL NUMERALS / 0–9</text>',
            '<text x="60" y="107" fill="#ccc4b9" font-family="sans-serif" font-size="15">Векторная реконструкция цифр с циферблата · установочный файл TTF рядом</text>']
    for i, (digit, (width, path)) in enumerate(DIGITS.items()):
        x, y = 60 + i % 5 * 225, 145 + i // 5 * 270
        rows.append(f'<rect x="{x}" y="{y}" width="195" height="225" rx="6" fill="#e9a32a"/>')
        # Centre the varying-width digits; font coordinates have Y pointing up.
        ox = x + (195 - width * .21) / 2
        rows.append(f'<path d="{path}" transform="translate({ox:.2f} {y+188}) scale(.21 -.21)" fill="#272321" fill-rule="evenodd"/>')
        rows.append(f'<text x="{x+14}" y="{y+212}" fill="#58402b" font-family="sans-serif" font-size="12">{digit}</text>')
    rows.append('<text x="60" y="720" fill="#c9c0b2" font-family="sans-serif" font-size="14">Рисунок выполнен по фотографии: исходные контуры производителя не предоставлены.</text>')
    rows.append('</svg>')
    (HERE / 'specimen.svg').write_text('\n'.join(rows), encoding='utf-8')

    # The PNG uses the actual compiled TTF, testing the installable artifact.
    canvas = Image.new('RGB', (1180, 455), '#212121')
    draw = ImageDraw.Draw(canvas)
    heading = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 23)
    large = ImageFont.truetype(str(HERE / 'DialNumeralsTrace-Regular.ttf'), 193)
    small = ImageFont.truetype(str(HERE / 'DialNumeralsTrace-Regular.ttf'), 98)
    draw.text((60, 36), 'DIAL NUMERALS / 0–9', font=heading, fill='#e9a32a')
    draw.rounded_rectangle((50, 100, 1130, 297), radius=6, fill='#e9a32a')
    draw.text((70, 112), '0123456789', font=large, fill='#272321')
    draw.text((60, 319), '10 11 12 13 14 15 16 17', font=small, fill='#e9a32a')
    canvas.save(HERE / 'specimen.png')


if __name__ == '__main__':
    build_font()
    build_specimens()
    print('Built DialNumeralsTrace-Regular.ttf, specimen.svg and specimen.png')

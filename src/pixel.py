# Each glyph is seven rows of five bits. Paths stay sharp in SVG image mode without web fonts.
FONT = {
'd':[1,1,1,15,17,17,15],
'A':[14,17,17,31,17,17,17], 'B':[30,17,17,30,17,17,30], 'C':[15,16,16,16,16,16,15],
'D':[30,17,17,17,17,17,30], 'E':[31,16,16,30,16,16,31], 'F':[31,16,16,30,16,16,16],
'G':[15,16,16,23,17,17,15], 'H':[17,17,17,31,17,17,17], 'I':[31,4,4,4,4,4,31],
'J':[7,2,2,2,2,18,12], 'K':[17,18,20,24,20,18,17], 'L':[16,16,16,16,16,16,31],
'M':[17,27,21,21,17,17,17], 'N':[17,25,25,21,19,19,17], 'O':[14,17,17,17,17,17,14],
'P':[30,17,17,30,16,16,16], 'Q':[14,17,17,17,21,18,13], 'R':[30,17,17,30,20,18,17],
'S':[15,16,16,14,1,1,30], 'T':[31,4,4,4,4,4,4], 'U':[17,17,17,17,17,17,14],
'V':[17,17,17,17,17,10,4], 'W':[17,17,17,21,21,27,17], 'X':[17,17,10,4,10,17,17],
'Y':[17,17,10,4,4,4,4], 'Z':[31,1,2,4,8,16,31], ' ':[0]*7, '+':[0,4,4,31,4,4,0],'-':[0,0,0,31,0,0,0],
'0':[14,17,17,17,17,17,14], '1':[4,12,4,4,4,4,14], '2':[14,17,1,2,4,8,31],
'3':[30,1,1,14,1,1,30], '4':[2,6,10,18,31,2,2], '5':[31,16,16,30,1,1,30],
'6':[14,16,16,30,17,17,14], '7':[31,1,2,4,8,8,8], '8':[14,17,17,14,17,17,14],
'9':[14,17,17,15,1,1,14],
}


def glyphs():
    result = []
    for ch, rows in FONT.items():
        if ch == ' ':
            continue
        path = ''
        for y, row in enumerate(rows):
            bits = format(row, '05b') + '0'
            x = 0
            while '1' in bits[x:]:
                a = bits.index('1', x)
                x = bits.index('0', a)
                path += f'M{a} {y}h{x-a}v1H{a}z'
        result.append(f'<path id="letter-{ch}" d="{path}"/>')
    return ''.join(result)


def use(ident, x=0, y=0, attr=''):
    return f'<use xlink:href="#{ident}" x="{x}" y="{y}" {attr}/>'


def label(text, x, y, color, size=2, center=False):
    text = 'd' if text == 'd' else str(text).upper()
    if center:
        x -= (6 * len(text) - 1) * size / 2
    letters = ''.join(use('letter-' + ch, i * 6) for i, ch in enumerate(text) if ch != ' ')
    return f'<g fill="{color}" transform="translate({x:g} {y:g}) scale({size:g})"><title>{text}</title>{letters}</g>'


def rect(x, y, w, h, color, attr=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {attr}/>'


def anim(key, seconds, delay, body, ease='ease-in-out'):
    return f'<g style="animation:{key} {seconds:g}s {ease} {-delay:g}s infinite">{body}</g>'


def place(x, y, content):
    return f'<g transform="translate({x} {y})">{content}</g>'


def halo(color, radius, opacity=.6):
    return f'<circle fill="url(#{color})" r="{radius}" opacity="{opacity}"/>'


def sprite(rows, palette, step=2):
    out = []
    for key, color in zip('123456789', palette):
        path = ''.join(f'M{x*step} {y*step}h{step}v{step}h-{step}z' for y, row in enumerate(rows.split())
                       for x, char in enumerate(row) if char == key)
        out.append(f'<path fill="{color}" d="{path}"/>')
    return ''.join(out)




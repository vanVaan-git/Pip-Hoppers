#!/usr/bin/env python3
"""Writes all original SVG graphics of Sky Hopper into skyhopper/assets/gfx."""
import os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'gfx')
os.makedirs(D, exist_ok=True)
def w(name, svg):
    open(os.path.join(D, name), 'w').write(svg.strip() + '\n')

# ---------------- player skins
SKINS = {
    'orange':   dict(main='#ff8a2a', light='#ffc15a', dark='#e8611f', belly='#fff1d6', lens='#9fe3ff', extra=''),
    'blau':     dict(main='#2f8fe0', light='#7cc4ff', dark='#1d5fa8', belly='#e6f4ff', lens='#ffe38a', extra=''),
    'gruen':    dict(main='#3fb25a', light='#8fe39a', dark='#26803c', belly='#effbe8', lens='#ffd0f0', extra=''),
    'pink':     dict(main='#ff6fae', light='#ffb3d6', dark='#d9407f', belly='#fff0f6', lens='#a8f0ff', extra=''),
    'lila':     dict(main='#7a4fd6', light='#b49bff', dark='#5130a3', belly='#efe8ff', lens='#9fffd8',
                     extra='<path d="M14 44 l2 -4 l2 4 l-4 -2.5 h4 z M48 16 l1.5 -3 l1.5 3 l-3 -1.8 h3 z" fill="#fff6a8"/>'),
    'gold':     dict(main='#e8b10e', light='#ffe680', dark='#b8860b', belly='#fff8dc', lens='#9fe3ff',
                     extra='<path d="M22 14 L24 4 L29 10 L32 2 L35 10 L40 4 L42 14 Z" fill="#ffd700" stroke="#b8860b" stroke-width="1.5"/><circle cx="32" cy="9" r="1.8" fill="#e0245e"/>'),
    'schnee':   dict(main='#e9eef5', light='#ffffff', dark='#aab6c6', belly='#ffffff', lens='#9fe3ff',
                     extra='<path d="M13 40 Q32 50 51 40 L51 45 Q32 55 13 45 Z" fill="#e04848"/><rect x="18" y="44" width="7" height="12" rx="2" fill="#e04848"/>'),
}
def pip(c):
    crest = '' if 'L32 2' in c['extra'] else f'<path d="M28 15 Q22 4 31 6 Q34 0 38 8 Q36 14 34 15 Z" fill="{c["dark"]}"/>'
    return f'''
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<defs><radialGradient id="b" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="{c['light']}"/><stop offset="1" stop-color="{c['main']}"/></radialGradient></defs>
<path d="M26 50 L24 58 M38 50 L40 58" stroke="#e8902a" stroke-width="3.2" stroke-linecap="round" fill="none"/>
<ellipse cx="19" cy="37" rx="11" ry="6" fill="{c['dark']}" transform="rotate(-25 19 37)"/>
{crest}
<circle cx="32" cy="34" r="20" fill="url(#b)"/>
<ellipse cx="35" cy="42" rx="11" ry="9" fill="{c['belly']}"/>
<rect x="12" y="25" width="40" height="5" fill="#5b3a1e"/>
<circle cx="38" cy="28" r="8.5" fill="#5b3a1e"/><circle cx="38" cy="28" r="6" fill="{c['lens']}"/>
<circle cx="40" cy="28" r="2.6" fill="#1d2b3a"/><circle cx="36" cy="25" r="1.8" fill="#fff"/>
<path d="M47 34 L58 38 L47 42 Z" fill="#ffd23a"/><path d="M48 38 H56" stroke="#d9a514" stroke-width="1"/>
{c['extra']}
</svg>'''
for k, c in SKINS.items(): w(f'pip_{k}.svg', pip(c))

# ---------------- platforms (70 x 18)
def plat(top, side, deco=''):
    return f'''
<svg xmlns="http://www.w3.org/2000/svg" width="70" height="18" viewBox="0 0 70 18">
<rect x="0" y="3" width="70" height="15" rx="7" fill="{side}"/>
<rect x="0" y="0" width="70" height="14" rx="7" fill="{top}"/>
<rect x="7" y="2.5" width="56" height="3" rx="1.5" fill="#fff" opacity=".35"/>
{deco}
</svg>'''
w('plat_normal.svg', plat('#4fc36b', '#2e8a46'))
w('plat_move.svg', plat('#4aa8ff', '#2669b8',
  '<path d="M10 9 l6 -3.5 v7 z M60 9 l-6 -3.5 v7 z" fill="#d8eeff"/>'))
w('plat_break.svg', plat('#b98250', '#7a5230',
  '<path d="M33 0 L38 6 L33 10 L36 14" stroke="#6a4424" stroke-width="2" fill="none"/><path d="M14 8 h8 M48 7 h8" stroke="#8f6038" stroke-width="1.5"/>'))
w('plat_vanish.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="70" height="18" viewBox="0 0 70 18">
<g fill="#ffffff" stroke="#b9c8d8" stroke-width="1.5">
<path d="M6 15 Q0 15 1 10 Q2 5 9 6 Q12 0 21 2 Q27 -1 33 3 Q40 -1 47 3 Q55 0 59 6 Q68 5 69 10 Q70 15 63 15 Z"/>
</g></svg>''')

# ---------------- items
w('spring.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="20" height="16" viewBox="0 0 20 16">
<path d="M3 15 L17 13 M3 12 L17 10 M3 9 L17 7" stroke="#8a8f99" stroke-width="2.4" stroke-linecap="round"/>
<rect x="0" y="1" width="20" height="5" rx="2" fill="#e04848"/></svg>''')
w('spring_open.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="20" height="28" viewBox="0 0 20 28">
<path d="M3 27 L17 24 M3 21 L17 18 M3 15 L17 12 M3 9 L17 7" stroke="#8a8f99" stroke-width="2.4" stroke-linecap="round"/>
<rect x="0" y="1" width="20" height="5" rx="2" fill="#e04848"/></svg>''')
w('rocket.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="28" height="40" viewBox="0 0 28 40">
<path d="M5 26 L0 36 L8 33 Z M23 26 L28 36 L20 33 Z" fill="#e04848"/>
<rect x="6" y="6" width="16" height="30" rx="8" fill="#eef2f7"/>
<path d="M6 14 Q14 -6 22 14 Z" fill="#e04848"/>
<circle cx="14" cy="22" r="4.5" fill="#4aa8ff" stroke="#2669b8" stroke-width="1.5"/>
<rect x="9" y="34" width="10" height="4" rx="1.5" fill="#8a8f99"/></svg>''')
w('shield.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 80 80">
<defs><radialGradient id="g" cx=".5" cy=".5" r=".5">
<stop offset=".6" stop-color="#9fe3ff" stop-opacity=".08"/><stop offset=".92" stop-color="#7cd0ff" stop-opacity=".45"/>
<stop offset="1" stop-color="#ffffff" stop-opacity=".9"/></radialGradient></defs>
<circle cx="40" cy="40" r="38" fill="url(#g)"/>
<path d="M18 26 Q24 14 38 12" stroke="#fff" stroke-width="4" stroke-linecap="round" fill="none" opacity=".8"/></svg>''')
w('shield_item.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">
<circle cx="16" cy="16" r="15" fill="#bfeaff" stroke="#4aa8ff" stroke-width="2"/>
<path d="M16 6 L24 9 V16 Q24 23 16 27 Q8 23 8 16 V9 Z" fill="#4aa8ff" stroke="#fff" stroke-width="1.5"/>
<path d="M12 16 l3 3 l6 -6" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round"/></svg>''')
w('shot.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 14 14">
<circle cx="7" cy="7" r="6.5" fill="#fff3a0" opacity=".55"/>
<ellipse cx="7" cy="7" rx="3.6" ry="4.6" fill="#ffb020" stroke="#c27a00" stroke-width="1"/>
<ellipse cx="6" cy="5.5" rx="1.2" ry="1.6" fill="#fff" opacity=".8"/></svg>''')

# ---------------- enemies
w('enemy_stachi.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60" viewBox="0 0 60 60">
<g fill="#5a24c7">''' + ''.join(
    f'<path d="M30 30 L{30+28*__import__("math").cos(a):.1f} {30+28*__import__("math").sin(a):.1f} L{30+18*__import__("math").cos(a+0.32):.1f} {30+18*__import__("math").sin(a+0.32):.1f} Z"/>'
    f'<path d="M30 30 L{30+28*__import__("math").cos(a):.1f} {30+28*__import__("math").sin(a):.1f} L{30+18*__import__("math").cos(a-0.32):.1f} {30+18*__import__("math").sin(a-0.32):.1f} Z"/>'
    for a in [i * 6.2832 / 10 for i in range(10)]) + '''</g>
<circle cx="30" cy="30" r="19" fill="#7a3cff"/>
<circle cx="23" cy="27" r="6" fill="#fff"/><circle cx="37" cy="27" r="6" fill="#fff"/>
<circle cx="24" cy="28" r="2.8" fill="#1b1030"/><circle cx="36" cy="28" r="2.8" fill="#1b1030"/>
<path d="M17 19 L27 23 M43 19 L33 23" stroke="#1b1030" stroke-width="2.2" stroke-linecap="round"/>
<path d="M24 39 Q30 34 36 39" stroke="#1b1030" stroke-width="2.2" fill="none" stroke-linecap="round"/></svg>''')
w('enemy_hornisse.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="48" viewBox="0 0 64 48">
<ellipse cx="26" cy="10" rx="12" ry="8" fill="#dff4ff" opacity=".8" stroke="#9fc3d8"/>
<ellipse cx="38" cy="9" rx="10" ry="7" fill="#dff4ff" opacity=".8" stroke="#9fc3d8"/>
<path d="M6 28 L0 30 L6 32 Z" fill="#3a2a10"/>
<ellipse cx="28" cy="30" rx="22" ry="13" fill="#ffc21a"/>
<path d="M16 18 Q13 30 16 42 M26 17 Q23 30 26 43 M36 18 Q33 30 36 42" stroke="#2a2010" stroke-width="5" fill="none"/>
<circle cx="50" cy="27" r="11" fill="#ffc21a"/>
<circle cx="53" cy="24" r="4.5" fill="#fff"/><circle cx="54.5" cy="24.5" r="2.2" fill="#2a2010"/>
<path d="M47 18 L57 21" stroke="#2a2010" stroke-width="2.2" stroke-linecap="round"/>
<path d="M50 34 Q55 31 60 34" stroke="#2a2010" stroke-width="2" fill="none"/>
<path d="M52 16 Q54 8 60 7" stroke="#2a2010" stroke-width="1.8" fill="none"/></svg>''')
w('enemy_gewitterwolke.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="90" height="60" viewBox="0 0 90 60">
<path d="M14 50 Q0 50 2 38 Q4 28 16 30 Q18 12 36 14 Q46 2 60 10 Q76 8 78 24 Q90 26 88 38 Q86 50 74 50 Z" fill="#5d6577" stroke="#3d4352" stroke-width="2"/>
<circle cx="34" cy="32" r="6" fill="#fff"/><circle cx="54" cy="32" r="6" fill="#fff"/>
<circle cx="35" cy="34" r="2.8" fill="#1d1f26"/><circle cx="53" cy="34" r="2.8" fill="#1d1f26"/>
<path d="M26 23 L38 27 M62 23 L50 27" stroke="#1d1f26" stroke-width="2.4" stroke-linecap="round"/>
<path d="M36 45 Q44 40 52 45" stroke="#1d1f26" stroke-width="2.4" fill="none" stroke-linecap="round"/>
<path d="M70 44 l-4 8 h4 l-3 7" stroke="#ffe14a" stroke-width="2" fill="none"/></svg>''')
w('enemy_blitz.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="18" height="36" viewBox="0 0 18 36">
<path d="M11 0 L2 19 H9 L5 36 L17 13 H10 L14 0 Z" fill="#ffe14a" stroke="#e0a800" stroke-width="1.5" stroke-linejoin="round"/></svg>''')
w('enemy_panzerkaefer.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="56" height="40" viewBox="0 0 56 40">
<path d="M12 32 L6 39 M22 34 L19 40 M34 34 L37 40 M44 32 L50 39" stroke="#1e2a2e" stroke-width="3" stroke-linecap="round"/>
<path d="M4 30 Q4 4 28 4 Q52 4 52 30 Z" fill="#1f8a8a" stroke="#125656" stroke-width="2"/>
<path d="M28 5 V30 M10 20 Q28 14 46 20" stroke="#125656" stroke-width="2" fill="none"/>
<circle cx="18" cy="14" r="2.5" fill="#8fe3e3"/><circle cx="38" cy="14" r="2.5" fill="#8fe3e3"/>
<ellipse cx="50" cy="28" rx="7" ry="6" fill="#2a3b40"/>
<circle cx="52" cy="26" r="2.4" fill="#ff5050"/>
<path d="M54 22 Q58 16 55 12" stroke="#2a3b40" stroke-width="2" fill="none"/></svg>''')
w('enemy_wirbel.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="80" viewBox="0 0 64 80">
<g fill="none" stroke-linecap="round">
<path d="M4 8 Q32 18 60 8" stroke="#9aa9c4" stroke-width="7"/>
<path d="M10 22 Q32 31 54 22" stroke="#8394b4" stroke-width="6"/>
<path d="M16 36 Q32 43 48 36" stroke="#7184a8" stroke-width="5.5"/>
<path d="M21 50 Q32 55 43 50" stroke="#5f739c" stroke-width="5"/>
<path d="M26 62 Q32 66 38 62" stroke="#4e6290" stroke-width="4.5"/>
<path d="M30 72 Q32 75 34 72" stroke="#3f5283" stroke-width="4"/></g>
<circle cx="25" cy="24" r="4" fill="#fff"/><circle cx="39" cy="24" r="4" fill="#fff"/>
<circle cx="25" cy="25" r="2" fill="#1d1f26"/><circle cx="39" cy="25" r="2" fill="#1d1f26"/></svg>''')

# ---------------- background
w('wolke.svg', '''
<svg xmlns="http://www.w3.org/2000/svg" width="120" height="60" viewBox="0 0 120 60">
<path d="M20 56 Q2 56 4 42 Q6 30 22 32 Q24 12 46 14 Q58 0 76 10 Q96 8 98 28 Q118 28 116 44 Q114 56 98 56 Z" fill="#ffffff"/></svg>''')


# ================= new playable characters (64x64, facing right)
w('char_eichhoernchen.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<path d="M22 52 C3 52 0 30 8 18 C13 9 27 8 27 19 C27 26 18 26 18 33 C18 42 27 45 22 52 Z" fill="#b5652b" stroke="#8a4a1c" stroke-width="1.5"/>
<path d="M10 22 C13 15 21 14 22 20 M9 32 C10 40 15 45 18 48" stroke="#e3a46a" stroke-width="2.5" fill="none" stroke-linecap="round"/>
<rect x="17" y="30" width="13" height="17" rx="4" fill="#3f7a3a" stroke="#2c5629" stroke-width="1.5"/>
<rect x="19" y="35" width="9" height="5" rx="1.5" fill="#56994f"/>
<ellipse cx="30" cy="57" rx="6" ry="3" fill="#8a4a1c"/><ellipse cx="42" cy="57" rx="6" ry="3" fill="#8a4a1c"/>
<ellipse cx="36" cy="43" rx="12" ry="13" fill="#c8743a"/>
<ellipse cx="39" cy="46" rx="7" ry="8.5" fill="#f3d2a8"/>
<path d="M27 32 L41 53" stroke="#2c5629" stroke-width="3" stroke-linecap="round"/>
<ellipse cx="48" cy="44" rx="4" ry="3" fill="#c8743a"/>
<path d="M33 16 L31 4 L39 12 Z" fill="#c8743a" stroke="#8a4a1c" stroke-width="1"/><path d="M33.5 13 L33 8 L36.5 12 Z" fill="#f0a9a0"/>
<path d="M43 12 L47 2 L50 13 Z" fill="#c8743a" stroke="#8a4a1c" stroke-width="1"/><path d="M45.5 11 L47 6 L48.5 11.5 Z" fill="#f0a9a0"/>
<circle cx="41" cy="24" r="12" fill="#c8743a"/>
<path d="M29 18 Q41 11 53 18 L53 22.5 Q41 15.5 29 22.5 Z" fill="#e0384a"/>
<path d="M30 20 L21 14 L23 23 Z M30 21 L22 25 L27 28 Z" fill="#e0384a"/>
<ellipse cx="50" cy="29" rx="6" ry="4.5" fill="#f3d2a8"/>
<circle cx="46" cy="24" r="3.3" fill="#2a1a10"/><circle cx="47" cy="23" r="1.1" fill="#fff"/>
<circle cx="55" cy="27.5" r="2" fill="#3a2214"/>
<rect x="49" y="32" width="3" height="3.2" rx=".6" fill="#fff"/>
<circle cx="42" cy="30" r="2.2" fill="#e88b6a" opacity=".6"/>
</svg>""")
w('char_robohund.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<path d="M15 38 L6 28" stroke="#8fa3b8" stroke-width="3" stroke-linecap="round"/><circle cx="6" cy="27" r="3" fill="#2f8fe0"/>
<g fill="#8fa3b8"><rect x="17" y="46" width="6" height="11" rx="2"/><rect x="27" y="46" width="6" height="11" rx="2"/>
<rect x="38" y="46" width="6" height="11" rx="2"/><rect x="47" y="46" width="6" height="11" rx="2"/></g>
<g fill="#2f8fe0"><rect x="16" y="55" width="8" height="4" rx="2"/><rect x="26" y="55" width="8" height="4" rx="2"/>
<rect x="37" y="55" width="8" height="4" rx="2"/><rect x="46" y="55" width="8" height="4" rx="2"/></g>
<rect x="13" y="32" width="42" height="18" rx="8" fill="#eef3f8" stroke="#8fa3b8" stroke-width="1.5"/>
<rect x="20" y="36" width="20" height="5" rx="2.5" fill="#2f8fe0"/>
<circle cx="47" cy="41" r="2.5" fill="#39e6ff"/>
<path d="M41 15 L39 4" stroke="#8fa3b8" stroke-width="2" stroke-linecap="round"/><circle cx="39" cy="3.5" r="2.8" fill="#ff4d6d"/>
<path d="M36 16 L33 6 L42 13 Z" fill="#2f8fe0"/>
<rect x="34" y="13" width="24" height="21" rx="7" fill="#eef3f8" stroke="#8fa3b8" stroke-width="1.5"/>
<rect x="52" y="23" width="10" height="10" rx="3" fill="#d5e1ec" stroke="#8fa3b8" stroke-width="1.2"/>
<rect x="58" y="23.5" width="4" height="3.5" rx="1.5" fill="#24303d"/>
<rect x="41" y="18" width="12" height="7" rx="3" fill="#1b2a3a"/>
<circle cx="45" cy="21.5" r="2.2" fill="#39e6ff"/><circle cx="50" cy="21.5" r="2.2" fill="#39e6ff"/>
<circle cx="45" cy="21.5" r="3.5" fill="#39e6ff" opacity=".25"/><circle cx="50" cy="21.5" r="3.5" fill="#39e6ff" opacity=".25"/>
<path d="M53 31 H58" stroke="#8fa3b8" stroke-width="1.2"/>
</svg>""")
w('char_pilzmagier.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<defs><radialGradient id="g" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffffff"/><stop offset=".55" stop-color="#fffbe0"/><stop offset="1" stop-color="#fff6a8" stop-opacity="0"/></radialGradient></defs>
<path d="M13 60 L20 22" stroke="#8a5a2b" stroke-width="3.5" stroke-linecap="round"/>
<circle cx="20" cy="19" r="8" fill="#9fffd8" opacity=".35"/><circle cx="20" cy="19" r="4.2" fill="#c9fff0" stroke="#5fd6b0" stroke-width="1"/>
<ellipse cx="30" cy="59" rx="6" ry="3" fill="#7a4a2a"/><ellipse cx="42" cy="59" rx="6" ry="3" fill="#7a4a2a"/>
<path d="M25 32 Q22 48 26 57 L46 57 Q50 48 47 32 Z" fill="#f4ead7" stroke="#c9b894" stroke-width="1.2"/>
<circle cx="21" cy="42" r="4" fill="#f4ead7" stroke="#c9b894" stroke-width="1"/>
<path d="M30 46 Q36 58 44 46 Q41 52 37 51 Q33 52 30 46 Z" fill="#ffffff" stroke="#d6d6d6" stroke-width=".8"/>
<ellipse cx="38" cy="39" rx="1.8" ry="2.6" fill="#2a1a10"/><ellipse cx="44" cy="39" rx="1.8" ry="2.6" fill="#2a1a10"/>
<circle cx="35" cy="43" r="2" fill="#f4a0a0" opacity=".7"/><circle cx="47" cy="43" r="2" fill="#f4a0a0" opacity=".7"/>
<path d="M39 44 Q41 46 43 44" stroke="#2a1a10" stroke-width="1.2" fill="none" stroke-linecap="round"/>
<path d="M6 32 Q8 4 34 4 Q60 4 62 32 Q34 39 6 32 Z" fill="#e0262f" stroke="#a3151c" stroke-width="1.8"/>
<path d="M14 22 Q20 10 32 8" stroke="#ff7a7f" stroke-width="2.5" fill="none" stroke-linecap="round" opacity=".7"/>
<g><circle cx="22" cy="18" r="6" fill="url(#g)"/><circle cx="22" cy="18" r="3" fill="#fff"/>
<circle cx="38" cy="12" r="6" fill="url(#g)"/><circle cx="38" cy="12" r="3.2" fill="#fff"/>
<circle cx="50" cy="22" r="5.5" fill="url(#g)"/><circle cx="50" cy="22" r="2.8" fill="#fff"/>
<circle cx="33" cy="26" r="5" fill="url(#g)"/><circle cx="33" cy="26" r="2.4" fill="#fff"/>
<circle cx="13" cy="28" r="4" fill="url(#g)"/><circle cx="13" cy="28" r="1.8" fill="#fff"/></g>
</svg>""")
def bear(main, light, dark):
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">
<defs><radialGradient id="j" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="{light}"/><stop offset="1" stop-color="{main}"/></radialGradient></defs>
<path d="M22 28 Q8 40 12 56 L24 50 Z" fill="#ffcc33" stroke="#d9a514" stroke-width="1.2"/>
<g fill="url(#j)" opacity=".94" stroke="{dark}" stroke-width="1">
<ellipse cx="25" cy="56" rx="7" ry="5"/><ellipse cx="40" cy="56" rx="7" ry="5"/>
<ellipse cx="18" cy="38" rx="5" ry="8" transform="rotate(25 18 38)"/><ellipse cx="48" cy="37" rx="5" ry="8" transform="rotate(-30 48 37)"/>
<ellipse cx="32" cy="43" rx="14" ry="13"/>
<circle cx="24" cy="10" r="5.5"/><circle cx="42" cy="10" r="5.5"/>
<ellipse cx="33" cy="21" rx="14" ry="12"/></g>
<ellipse cx="41" cy="25" rx="6.5" ry="4.5" fill="{light}" opacity=".9"/>
<ellipse cx="45" cy="23.5" rx="2" ry="1.5" fill="#3a0a12"/>
<circle cx="35" cy="18" r="2.2" fill="#2a0a10"/><circle cx="43" cy="17" r="2.2" fill="#2a0a10"/>
<circle cx="35.7" cy="17.3" r=".8" fill="#fff"/><circle cx="43.7" cy="16.3" r=".8" fill="#fff"/>
<path d="M39 28 Q42 30 45 27.5" stroke="#3a0a12" stroke-width="1.2" fill="none" stroke-linecap="round"/>
<path d="M33 37 L35 41 L39 41.5 L36 44 L37 48 L33 46 L29 48 L30 44 L27 41.5 L31 41 Z" fill="#ffcc33" stroke="#d9a514" stroke-width=".8"/>
<ellipse cx="25" cy="15" rx="4" ry="2.5" fill="#fff" opacity=".55" transform="rotate(-30 25 15)"/>
<ellipse cx="24" cy="38" rx="3" ry="5" fill="#fff" opacity=".35"/>
</svg>"""
w('char_gummibaer_kirsche.svg', bear('#d7192f', '#ff7a8a', '#9e0f20'))
w('char_gummibaer_apfel.svg', bear('#4fbf2a', '#b6f27a', '#2f8a14'))

# ================= projectiles & coin
w('proj_eichel.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="16" height="20" viewBox="0 0 16 20">
<path d="M8 0 V3" stroke="#6b4422" stroke-width="2" stroke-linecap="round"/>
<ellipse cx="8" cy="12.5" rx="5.6" ry="7" fill="#d1913f" stroke="#9c6526" stroke-width="1"/>
<path d="M1 7 Q8 0 15 7 Q15 9 8 9 Q1 9 1 7 Z" fill="#7a5130" stroke="#5a3a20" stroke-width="1"/>
<path d="M4 6 L6 8 M8 4 L8 8 M12 6 L10 8" stroke="#a37a52" stroke-width=".8"/>
<ellipse cx="6" cy="12" rx="1.3" ry="2.5" fill="#fff" opacity=".45"/></svg>""")
w('proj_laserknochen.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="12" viewBox="0 0 24 12">
<rect x="1" y="1" width="22" height="10" rx="5" fill="#39e6ff" opacity=".3"/>
<g fill="#e8fdff" stroke="#39e6ff" stroke-width="1.2">
<path d="M6 4 H18 V8 H6 Z"/><circle cx="4.5" cy="3.8" r="2.5"/><circle cx="4.5" cy="8.2" r="2.5"/>
<circle cx="19.5" cy="3.8" r="2.5"/><circle cx="19.5" cy="8.2" r="2.5"/></g></svg>""")
w('proj_spore.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">
<defs><radialGradient id="s" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#f4ffc0"/><stop offset=".6" stop-color="#a8e04a"/><stop offset="1" stop-color="#6fa82a"/></radialGradient></defs>
<circle cx="10" cy="10" r="9.5" fill="#c8ff6a" opacity=".3"/>
<circle cx="10" cy="10" r="6.5" fill="url(#s)" stroke="#5d8f22" stroke-width=".8"/>
<circle cx="8" cy="8" r="1.2" fill="#fff"/><circle cx="12.5" cy="11" r="1" fill="#e8ffb0"/><circle cx="9" cy="13" r=".9" fill="#e8ffb0"/></svg>""")
w('proj_zuckerperle.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12">
<defs><radialGradient id="p" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset=".5" stop-color="#ffd0ea"/><stop offset="1" stop-color="#ff7fc4"/></radialGradient></defs>
<circle cx="6" cy="6" r="5.2" fill="url(#p)" stroke="#e05ca8" stroke-width=".7"/></svg>""")
w('coin.svg', """
<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 26 26">
<circle cx="13" cy="13" r="12" fill="#ffd23a" stroke="#c99a0a" stroke-width="1.6"/>
<circle cx="13" cy="13" r="8.5" fill="#ffe27a" stroke="#e0b21a" stroke-width="1.2"/>
<path d="M13 6.5 L14.9 10.8 L19.5 11.2 L16 14.2 L17.1 18.8 L13 16.4 L8.9 18.8 L10 14.2 L6.5 11.2 L11.1 10.8 Z" fill="#f5b800" stroke="#c99a0a" stroke-width=".8"/>
<path d="M6 8 Q8 4.5 12 4" stroke="#fff" stroke-width="1.6" fill="none" stroke-linecap="round" opacity=".8"/></svg>""")
print('\n'.join(sorted(os.listdir(D))))

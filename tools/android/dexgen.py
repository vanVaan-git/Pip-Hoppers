"""DEX (035) assembler for Sky Hopper v3.

Design goal: the app must always open.
  MainActivity  - same core as v1 (WebView + index.html). Everything else is wrapped in
                  catch-all try blocks, so a failure only disables that feature.
  Bridge        - separate class: accelerometer listener + @JavascriptInterface methods.
                  Created through a static factory inside a try block; if the class cannot be
                  loaded or verified on a device, the game simply runs without sensor/bridge.
"""
import hashlib, struct, zlib

def uleb(n):
    out = bytearray()
    while True:
        b = n & 0x7f; n >>= 7
        if n: out.append(b | 0x80)
        else: out.append(b); return bytes(out)

MA = 'Lcom/skyhopper/game/MainActivity;'
BR = 'Lcom/skyhopper/game/Bridge;'
ACT = 'Landroid/app/Activity;'
OBJ = 'Ljava/lang/Object;'
STR = 'Ljava/lang/String;'
BUNDLE = 'Landroid/os/Bundle;'
VIEW = 'Landroid/view/View;'
CTX = 'Landroid/content/Context;'
WV = 'Landroid/webkit/WebView;'
WS = 'Landroid/webkit/WebSettings;'
VCB = 'Landroid/webkit/ValueCallback;'
JSI = 'Landroid/webkit/JavascriptInterface;'
SM = 'Landroid/hardware/SensorManager;'
SENSOR = 'Landroid/hardware/Sensor;'
SEV = 'Landroid/hardware/SensorEvent;'
SEL = 'Landroid/hardware/SensorEventListener;'
URL = 'file:///android_asset/index.html'

def m(c, n, r, *ps): return ('M', c, n, r, tuple(ps))
def f(c, n, t): return ('F', c, n, t)

# ---- instruction helpers (symbolic; resolved during assembly)
OPS_INV = {'virtual': 0x6e, 'super': 0x6f, 'direct': 0x70, 'static': 0x71}
def inv(kind, meth, *regs): return ('inv', OPS_INV[kind], meth, regs)
def new(r, t): return ('new', r, t)
def c4(r, v): return ('c4', r, v)
def c16(r, v): return ('c16', r, v)
def cs(r, s): return ('cs', r, s)
def mro(r): return ('mro', r)            # move-result-object
def mr(r): return ('mr', r)              # move-result
def cast(r, t): return ('cast', r, t)
IGET, IGET_OBJ, IGET_BOOL, IPUT, IPUT_OBJ, IPUT_BOOL = 0x52, 0x54, 0x55, 0x59, 0x5b, 0x5c
def fld(op, a, b, fl): return ('fld', op, a, b, fl)
def aget(a, b, c): return ('aget', a, b, c)
def ifz(r, lab): return ('if', 0x38, r, lab)    # if-eqz
def ifnz(r, lab): return ('if', 0x39, r, lab)   # if-nez
def L(name): return ('label', name)
RV = ('rv',)
def ret(r): return ('ret', r)
def retobj(r): return ('retobj', r)

def js(rw, rs, rn, code):
    return [cs(rs, code), c4(rn, 0), inv('virtual', m(WV, 'evaluateJavascript', 'V', STR, VCB), rw, rs, rn)]

F_WV, F_BR = f(MA, 'wv', WV), f(MA, 'br', BR)
F_ACT, F_SM, F_TILT, F_OK = f(BR, 'act', ACT), f(BR, 'sm', SM), f(BR, 'tilt', 'F'), f(BR, 'ok', 'Z')
F_VALUES = f(SEV, 'values', '[F')

# method: (name, ret, params, access, registers, code, tries[(start,end,handler)], annotated)
MAIN_METHODS = [
    ('<init>', 'V', (), 0x10001, 1, [inv('direct', m(ACT, '<init>', 'V'), 0), RV], [], False),
    # onCreate: v0 webview, v1/v2 temps, v3 this, v4 bundle
    ('onCreate', 'V', (BUNDLE,), 0x4, 5, [
        inv('super', m(ACT, 'onCreate', 'V', BUNDLE), 3, 4),
        new(0, WV),
        inv('direct', m(WV, '<init>', 'V', CTX), 0, 3),
        fld(IPUT_OBJ, 0, 3, F_WV),
        inv('virtual', m(WV, 'getSettings', WS), 0), mro(1),
        c4(2, 1),
        inv('virtual', m(WS, 'setJavaScriptEnabled', 'V', 'Z'), 1, 2),
        inv('virtual', m(WS, 'setDomStorageEnabled', 'V', 'Z'), 1, 2),
        L('t0'),
        c4(2, 0),
        inv('virtual', m(WS, 'setMediaPlaybackRequiresUserGesture', 'V', 'Z'), 1, 2),
        L('t0e'), L('c0'), L('t1'),
        inv('static', m(BR, 'create', BR, ACT), 3), mro(1),
        fld(IPUT_OBJ, 1, 3, F_BR),
        cs(2, 'Android'),
        inv('virtual', m(WV, 'addJavascriptInterface', 'V', OBJ, STR), 0, 1, 2),
        L('t1e'), L('c1'),
        c16(2, 0x1706),
        inv('virtual', m(VIEW, 'setSystemUiVisibility', 'V', 'I'), 0, 2),
        cs(1, URL),
        inv('virtual', m(WV, 'loadUrl', 'V', STR), 0, 1),
        inv('virtual', m(ACT, 'setContentView', 'V', VIEW), 3, 0),
        RV], [('t0', 't0e', 'c0'), ('t1', 't1e', 'c1')], False),
    # onResume: v0..v2 temps, v3 this
    ('onResume', 'V', (), 0x4, 4, [
        inv('super', m(ACT, 'onResume', 'V'), 3),
        L('t0'),
        fld(IGET_OBJ, 0, 3, F_WV),
        inv('virtual', m(WV, 'onResume', 'V'), 0)] + js(0, 1, 2, 'window.onAppResume&&onAppResume()') + [
        L('t0e'), L('c0'), L('t1'),
        fld(IGET_OBJ, 0, 3, F_BR),
        ifz(0, 'end'),
        inv('virtual', m(BR, 'start', 'V'), 0),
        L('t1e'), L('end'),
        RV], [('t0', 't0e', 'c0'), ('t1', 't1e', 'end')], False),
    ('onPause', 'V', (), 0x4, 4, [
        L('t0'),
        fld(IGET_OBJ, 0, 3, F_WV)] + js(0, 1, 2, 'window.onAppPause&&onAppPause()') + [
        inv('virtual', m(WV, 'onPause', 'V'), 0),
        L('t0e'), L('c0'), L('t1'),
        fld(IGET_OBJ, 0, 3, F_BR),
        ifz(0, 'sup'),
        inv('virtual', m(BR, 'stop', 'V'), 0),
        L('t1e'), L('sup'),
        inv('super', m(ACT, 'onPause', 'V'), 3),
        RV], [('t0', 't0e', 'c0'), ('t1', 't1e', 'sup')], False),
    ('onBackPressed', 'V', (), 0x1, 4, [
        L('t0'),
        fld(IGET_OBJ, 0, 3, F_WV)] + js(0, 1, 2, 'window.onBack&&onBack()') + [
        L('t0e'),
        RV,
        L('c0'),
        inv('super', m(ACT, 'onBackPressed', 'V'), 3),
        RV], [('t0', 't0e', 'c0')], False),
]

BRIDGE_METHODS = [
    ('<init>', 'V', (ACT,), 0x10001, 2, [
        inv('direct', m(OBJ, '<init>', 'V'), 0),
        fld(IPUT_OBJ, 1, 0, F_ACT),
        RV], [], False),
    ('create', BR, (ACT,), 0x9, 2, [
        new(0, BR),
        inv('direct', m(BR, '<init>', 'V', ACT), 0, 1),
        retobj(0)], [], False),
    # start: v0 sm, v1 sensor/temp, v2 temp, v3 this
    ('start', 'V', (), 0x1, 4, [
        fld(IGET_OBJ, 0, 3, F_SM),
        ifnz(0, 'have'),
        fld(IGET_OBJ, 0, 3, F_ACT),
        cs(1, 'sensor'),
        inv('virtual', m(ACT, 'getSystemService', OBJ, STR), 0, 1), mro(0),
        cast(0, SM),
        fld(IPUT_OBJ, 0, 3, F_SM),
        ifz(0, 'out'),
        L('have'),
        c4(1, 1),
        inv('virtual', m(SM, 'getDefaultSensor', SENSOR, 'I'), 0, 1), mro(1),
        ifz(1, 'out'),
        c4(2, 1),
        inv('virtual', m(SM, 'registerListener', 'Z', SEL, SENSOR, 'I'), 0, 3, 1, 2), mr(0),
        fld(IPUT_BOOL, 0, 3, F_OK),
        L('out'),
        RV], [], False),
    ('stop', 'V', (), 0x1, 2, [
        fld(IGET_OBJ, 0, 1, F_SM),
        ifz(0, 'out'),
        inv('virtual', m(SM, 'unregisterListener', 'V', SEL), 0, 1),
        L('out'),
        RV], [], False),
    ('onSensorChanged', 'V', (SEV,), 0x1, 4, [
        fld(IGET_OBJ, 0, 3, F_VALUES),
        c4(1, 0),
        aget(0, 0, 1),
        fld(IPUT, 0, 2, F_TILT),
        RV], [], False),
    ('onAccuracyChanged', 'V', (SENSOR, 'I'), 0x1, 3, [RV], [], False),
    ('getTilt', 'F', (), 0x1, 2, [fld(IGET, 0, 1, F_TILT), ret(0)], [], True),
    ('hasSensor', 'Z', (), 0x1, 2, [fld(IGET_BOOL, 0, 1, F_OK), ret(0)], [], True),
    ('exitApp', 'V', (), 0x1, 2, [
        fld(IGET_OBJ, 0, 1, F_ACT),
        inv('virtual', m(ACT, 'finish', 'V'), 0),
        RV], [], True),
]

def make_classes(level):
    """Diagnostic levels, each adds one building block on top of the previous one:
    1 instance field  2 +onResume/onPause/onBackPressed overrides  3 +try/catch blocks
    4 +second class (Bridge) with static factory + JS interface object (no interface, no annotation)
    5 +implements SensorEventListener & accelerometer code   6 +@JavascriptInterface annotations (= full app)"""
    def head(try_media):
        c = [inv('super', m(ACT, 'onCreate', 'V', BUNDLE), 3, 4),
             new(0, WV), inv('direct', m(WV, '<init>', 'V', CTX), 0, 3),
             fld(IPUT_OBJ, 0, 3, F_WV),
             inv('virtual', m(WV, 'getSettings', WS), 0), mro(1), c4(2, 1),
             inv('virtual', m(WS, 'setJavaScriptEnabled', 'V', 'Z'), 1, 2),
             inv('virtual', m(WS, 'setDomStorageEnabled', 'V', 'Z'), 1, 2)]
        if try_media:
            c += [L('t0'), c4(2, 0), inv('virtual', m(WS, 'setMediaPlaybackRequiresUserGesture', 'V', 'Z'), 1, 2), L('t0e'), L('c0')]
        return c
    tail = [c16(2, 0x1706), inv('virtual', m(VIEW, 'setSystemUiVisibility', 'V', 'I'), 0, 2),
            cs(1, URL), inv('virtual', m(WV, 'loadUrl', 'V', STR), 0, 1),
            inv('virtual', m(ACT, 'setContentView', 'V', VIEW), 3, 0), RV]
    init = MAIN_METHODS[0]
    if level == 1:
        return [dict(name=MA, sup=ACT, ifaces=(), fields=[F_WV],
                     methods=[init, ('onCreate', 'V', (BUNDLE,), 0x4, 5, head(False) + tail, [], False)])]
    if level in (2, 3):
        t = level == 3
        T = lambda *x: list(x) if t else []
        lab = lambda *names: [L(n) for n in names] if t else []
        methods = [init,
            ('onCreate', 'V', (BUNDLE,), 0x4, 5, head(t) + tail, T(('t0', 't0e', 'c0')), False),
            ('onResume', 'V', (), 0x4, 4, [inv('super', m(ACT, 'onResume', 'V'), 3)] + lab('t0') +
                [fld(IGET_OBJ, 0, 3, F_WV), inv('virtual', m(WV, 'onResume', 'V'), 0)] +
                js(0, 1, 2, 'window.onAppResume&&onAppResume()') + lab('t0e', 'c0') + [RV], T(('t0', 't0e', 'c0')), False),
            ('onPause', 'V', (), 0x4, 4, lab('t0') + [fld(IGET_OBJ, 0, 3, F_WV)] +
                js(0, 1, 2, 'window.onAppPause&&onAppPause()') + [inv('virtual', m(WV, 'onPause', 'V'), 0)] +
                lab('t0e', 'c0') + [inv('super', m(ACT, 'onPause', 'V'), 3), RV], T(('t0', 't0e', 'c0')), False),
            ('onBackPressed', 'V', (), 0x1, 4, lab('t0') + [fld(IGET_OBJ, 0, 3, F_WV)] +
                js(0, 1, 2, 'window.onBack&&onBack()') + lab('t0e') + [RV] +
                (lab('c0') + [inv('super', m(ACT, 'onBackPressed', 'V'), 3), RV] if t else []), T(('t0', 't0e', 'c0')), False)]
        return [dict(name=MA, sup=ACT, ifaces=(), fields=[F_WV], methods=methods)]
    bridge, ifaces, bfields = BRIDGE_METHODS, (SEL,), [F_ACT, F_SM, F_TILT, F_OK]
    if level == 4:
        bridge = [x for x in BRIDGE_METHODS if x[0] in ('<init>', 'create', 'getTilt', 'hasSensor', 'exitApp')] + [
            ('start', 'V', (), 0x1, 1, [RV], [], False), ('stop', 'V', (), 0x1, 1, [RV], [], False)]
        ifaces, bfields = (), [F_ACT, F_TILT, F_OK]
    if level < 6:
        bridge = [(n, r, p, a, rg, c, t, False) for (n, r, p, a, rg, c, t, an) in bridge]
    return [dict(name=MA, sup=ACT, ifaces=(), fields=[F_WV, F_BR], methods=MAIN_METHODS),
            dict(name=BR, sup=OBJ, ifaces=ifaces, fields=bfields, methods=bridge)]


# ---------------------------------------------------------------- level 7: push design (no annotations)
# Java pushes sensor values into the page (evaluateJavascript), and the Back button asks the page
# through a ValueCallback whether to exit. No @JavascriptInterface, no JS->Java calls.
F_BWV = f(BR, 'wv', WV)
STRCLS = STR
PUSH_BRIDGE = [
    ('<init>', 'V', (ACT, WV), 0x10001, 3, [
        inv('direct', m(OBJ, '<init>', 'V'), 0),
        fld(IPUT_OBJ, 1, 0, F_ACT),
        fld(IPUT_OBJ, 2, 0, F_BWV),
        RV], [], False),
    ('create', BR, (ACT, WV), 0x9, 3, [
        new(0, BR),
        inv('direct', m(BR, '<init>', 'V', ACT, WV), 0, 1, 2),
        retobj(0)], [], False),
    BRIDGE_METHODS[2],          # start (accelerometer registration)
    BRIDGE_METHODS[3],          # stop
    # onSensorChanged: v0..v3 temps, v4 this, v5 event
    ('onSensorChanged', 'V', (SEV,), 0x1, 6, [
        fld(IGET_OBJ, 0, 5, F_VALUES),
        c4(1, 0),
        aget(0, 0, 1),
        inv('static', m(STR, 'valueOf', STR, 'F'), 0), mro(0),
        cs(1, 'window.onTilt&&onTilt('),
        inv('virtual', m(STR, 'concat', STR, STR), 1, 0), mro(1),
        cs(0, ')'),
        inv('virtual', m(STR, 'concat', STR, STR), 1, 0), mro(1),
        fld(IGET_OBJ, 0, 4, F_BWV),
        c4(2, 0),
        inv('virtual', m(WV, 'evaluateJavascript', 'V', STR, VCB), 0, 1, 2),
        RV], [], False),
    ('onAccuracyChanged', 'V', (SENSOR, 'I'), 0x1, 3, [RV], [], False),
    # ValueCallback.onReceiveValue(Object): page answered onBack(); "exit" closes the app
    ('onReceiveValue', 'V', (OBJ,), 0x1, 3, [
        ifz(2, 'out'),
        cs(0, '"exit"'),
        inv('virtual', m(STR, 'equals', 'Z', OBJ), 0, 2), mr(0),
        ifz(0, 'out'),
        fld(IGET_OBJ, 0, 1, F_ACT),
        inv('virtual', m(ACT, 'finish', 'V'), 0),
        L('out'),
        RV], [], False),
]
PUSH_MAIN = [
    MAIN_METHODS[0],
    ('onCreate', 'V', (BUNDLE,), 0x4, 5, [
        inv('super', m(ACT, 'onCreate', 'V', BUNDLE), 3, 4),
        new(0, WV), inv('direct', m(WV, '<init>', 'V', CTX), 0, 3),
        fld(IPUT_OBJ, 0, 3, F_WV),
        inv('virtual', m(WV, 'getSettings', WS), 0), mro(1), c4(2, 1),
        inv('virtual', m(WS, 'setJavaScriptEnabled', 'V', 'Z'), 1, 2),
        inv('virtual', m(WS, 'setDomStorageEnabled', 'V', 'Z'), 1, 2),
        L('t0'), c4(2, 0),
        inv('virtual', m(WS, 'setMediaPlaybackRequiresUserGesture', 'V', 'Z'), 1, 2),
        L('t0e'), L('c0'), L('t1'),
        inv('static', m(BR, 'create', BR, ACT, WV), 3, 0), mro(1),
        fld(IPUT_OBJ, 1, 3, F_BR),
        L('t1e'), L('c1'),
        c16(2, 0x1706), inv('virtual', m(VIEW, 'setSystemUiVisibility', 'V', 'I'), 0, 2),
        cs(1, URL), inv('virtual', m(WV, 'loadUrl', 'V', STR), 0, 1),
        inv('virtual', m(ACT, 'setContentView', 'V', VIEW), 3, 0), RV],
        [('t0', 't0e', 'c0'), ('t1', 't1e', 'c1')], False),
    MAIN_METHODS[2],            # onResume (wv.onResume, JS resume, bridge.start)
    MAIN_METHODS[3],            # onPause
    ('onBackPressed', 'V', (), 0x1, 4, [
        L('t0'),
        fld(IGET_OBJ, 0, 3, F_WV),
        fld(IGET_OBJ, 2, 3, F_BR),
        ifz(2, 'sup'),
        cs(1, "window.onBack?onBack():''"),
        inv('virtual', m(WV, 'evaluateJavascript', 'V', STR, VCB), 0, 1, 2),
        L('t0e'),
        RV,
        L('sup'),
        inv('super', m(ACT, 'onBackPressed', 'V'), 3),
        RV], [('t0', 't0e', 'sup')], False),
]
def push_classes():
    return [dict(name=MA, sup=ACT, ifaces=(), fields=[F_WV, F_BR], methods=PUSH_MAIN),
            dict(name=BR, sup=OBJ, ifaces=(SEL, VCB), fields=[F_ACT, F_BWV, F_SM, F_OK], methods=PUSH_BRIDGE)]

CLASSES = None

def shorty(r, ps):
    g = lambda t: 'L' if t[0] in 'L[' else t
    return g(r) + ''.join(g(p) for p in ps)

def build(level=7):
    global CLASSES
    CLASSES = push_classes() if level == 7 else make_classes(level)
    mrefs, frefs, types, strs = set(), set(), set(), set()
    if any(x[7] for c in CLASSES for x in c['methods']): types.add(JSI)
    for c in CLASSES:
        types.update([c['name'], c['sup']]); types.update(c['ifaces']); frefs.update(c['fields'])
        for (name, r, ps, acc, regs, code, tries, ann) in c['methods']:
            mrefs.add(('M', c['name'], name, r, ps))
            for i in code:
                if i[0] == 'inv': mrefs.add(i[2])
                elif i[0] in ('new', 'cast'): types.add(i[2])
                elif i[0] == 'cs': strs.add(i[2])
                elif i[0] == 'fld': frefs.add(i[4])
    for _, c, n, r, ps in mrefs: types.update([c, r]); types.update(ps); strs.update([n, shorty(r, ps)])
    for _, c, n, t in frefs: types.update([c, t]); strs.add(n)
    strs.update(types)
    strings = sorted(strs, key=lambda s: s.encode('utf-16-be')); sidx = {s: i for i, s in enumerate(strings)}
    types = sorted(types, key=lambda t: sidx[t]); tidx = {t: i for i, t in enumerate(types)}
    protos = sorted({(x[3], x[4]) for x in mrefs}, key=lambda p: (tidx[p[0]], [tidx[q] for q in p[1]]))
    pidx = {p: i for i, p in enumerate(protos)}
    mlist = sorted(mrefs, key=lambda x: (tidx[x[1]], sidx[x[2]], pidx[(x[3], x[4])])); midx = {x: i for i, x in enumerate(mlist)}
    flist = sorted(frefs, key=lambda x: (tidx[x[1]], sidx[x[2]], tidx[x[3]])); fidx = {x: i for i, x in enumerate(flist)}

    SIZES = {'inv': 3, 'new': 2, 'cast': 2, 'c4': 1, 'c16': 2, 'cs': 2, 'mro': 1, 'mr': 1, 'fld': 2, 'aget': 2,
             'if': 2, 'rv': 1, 'ret': 1, 'retobj': 1, 'label': 0}
    def asm(code):
        labels, pc = {}, 0
        for i in code:
            if i[0] == 'label': labels[i[1]] = pc
            pc += SIZES[i[0]]
        w, outs, pc = [], 0, 0
        for i in code:
            k = i[0]
            if k == 'inv':
                op, meth, regs = i[1], i[2], list(i[3]); outs = max(outs, len(regs))
                assert len(regs) == len(meth[4]) + (0 if op == 0x71 else 1), meth
                C, D, E, F_, G = regs + [0] * (5 - len(regs))
                w += [(len(regs) << 12) | (G << 8) | op, midx[meth], (F_ << 12) | (E << 8) | (D << 4) | C]
            elif k == 'new': w += [(i[1] << 8) | 0x22, tidx[i[2]]]
            elif k == 'cast': w += [(i[1] << 8) | 0x1f, tidx[i[2]]]
            elif k == 'c4': w += [((i[2] & 15) << 12) | (i[1] << 8) | 0x12]
            elif k == 'c16': w += [(i[1] << 8) | 0x13, i[2] & 0xffff]
            elif k == 'cs': w += [(i[1] << 8) | 0x1a, sidx[i[2]]]
            elif k == 'mro': w += [(i[1] << 8) | 0x0c]
            elif k == 'mr': w += [(i[1] << 8) | 0x0a]
            elif k == 'fld': w += [(i[3] << 12) | (i[2] << 8) | i[1], fidx[i[4]]]
            elif k == 'aget': w += [(i[1] << 8) | 0x44, (i[3] << 8) | i[2]]
            elif k == 'if': w += [(i[2] << 8) | i[1], (labels[i[3]] - pc) & 0xffff]
            elif k == 'rv': w += [0x000e]
            elif k == 'ret': w += [(i[1] << 8) | 0x0f]
            elif k == 'retobj': w += [(i[1] << 8) | 0x11]
            elif k == 'label': pass
            else: raise ValueError(k)
            pc += SIZES[k]
        assert pc == len(w)
        return w, outs, labels

    ns, nt, np_, nf, nm, nc = len(strings), len(types), len(protos), len(flist), len(mlist), len(CLASSES)
    off = 0x70
    o_str = off; off += 4 * ns
    o_typ = off; off += 4 * nt
    o_pro = off; off += 12 * np_
    o_fld = off; off += 8 * nf
    o_met = off; off += 8 * nm
    o_cls = off; off += 32 * nc
    data_off = off
    data = bytearray()
    here = lambda: data_off + len(data)
    def al4():
        while here() % 4: data.append(0)

    # code items
    al4(); o_code = here(); code_offs = {}; ncode = 0
    for c in CLASSES:
        for (name, r, ps, acc, regs, code, tries, ann) in c['methods']:
            al4(); code_offs[(c['name'], name)] = here(); ncode += 1
            w, outs, labels = asm(code)
            ins = len(ps) + (0 if acc & 0x8 else 1)
            assert ins <= regs
            item = struct.pack('<HHHHII', regs, ins, outs, len(tries), 0, len(w)) + struct.pack('<%dH' % len(w), *w)
            if tries:
                if len(w) % 2: item += b'\0\0'
                handlers = []                                  # one catch-all handler per distinct target
                for (_, _, h) in tries:
                    if h not in handlers: handlers.append(h)
                hl = bytearray(uleb(len(handlers))); hoff = {}
                for h in handlers:
                    hoff[h] = len(hl); hl += b'\x00' + uleb(labels[h])     # size 0 -> catch-all only
                for (s, e, h) in tries:
                    assert labels[e] > labels[s]
                    item += struct.pack('<IHH', labels[s], labels[e] - labels[s], hoff[h])
                item += bytes(hl)
            data += item
    # type lists
    tls = {ps for _, ps in protos if ps} | {c['ifaces'] for c in CLASSES if c['ifaces']}
    tls = sorted(tls, key=lambda ps: [tidx[q] for q in ps])
    al4(); o_tl = here(); tl_offs = {}
    for ps in tls:
        al4(); tl_offs[ps] = here()
        data += struct.pack('<I', len(ps)) + b''.join(struct.pack('<H', tidx[q]) for q in ps)
    # string data
    o_sd = here(); sd_offs = []
    for s in strings: sd_offs.append(here()); data += uleb(len(s)) + s.encode('ascii') + b'\0'
    # annotation item (RUNTIME @JavascriptInterface) + set
    has_ann = any(x[7] for c in CLASSES for x in c['methods'])
    o_ai = o_as = 0
    if has_ann:
        o_ai = here(); data += bytes([0x01]) + uleb(tidx[JSI]) + uleb(0)
        al4(); o_as = here(); data += struct.pack('<II', 1, o_ai)
    # annotations directories (only classes with annotated methods)
    al4(); o_ad0 = here(); ad_offs = {}; nad = 0
    for c in CLASSES:
        ann = sorted(midx[('M', c['name'], x[0], x[1], x[2])] for x in c['methods'] if x[7])
        if not ann: continue
        al4(); ad_offs[c['name']] = here(); nad += 1
        data += struct.pack('<IIII', 0, 0, len(ann), 0)
        for mi in ann: data += struct.pack('<II', mi, o_as)
    # class data
    o_cd0 = here(); cd_offs = {}
    for c in CLASSES:
        cd_offs[c['name']] = here()
        ifl = sorted(fidx[x] for x in c['fields'])
        direct = sorted([x for x in c['methods'] if x[0] == '<init>' or x[3] & 0x8], key=lambda x: midx[('M', c['name'], x[0], x[1], x[2])])
        virt = sorted([x for x in c['methods'] if not (x[0] == '<init>' or x[3] & 0x8)], key=lambda x: midx[('M', c['name'], x[0], x[1], x[2])])
        data += uleb(0) + uleb(len(ifl)) + uleb(len(direct)) + uleb(len(virt))
        prev = 0
        for k, fi in enumerate(ifl): data += uleb(fi - prev if k else fi) + uleb(0); prev = fi
        for group in (direct, virt):
            prev = 0
            for k, x in enumerate(group):
                mi = midx[('M', c['name'], x[0], x[1], x[2])]
                data += uleb(mi - prev if k else mi) + uleb(x[3]) + uleb(code_offs[(c['name'], x[0])]); prev = mi
    # map
    al4(); o_map = here()
    items = [(0x0000, 1, 0), (0x0001, ns, o_str), (0x0002, nt, o_typ), (0x0003, np_, o_pro), (0x0004, nf, o_fld),
             (0x0005, nm, o_met), (0x0006, nc, o_cls), (0x2001, ncode, o_code), (0x1001, len(tls), o_tl),
             (0x2002, ns, o_sd)] + ([(0x2004, 1, o_ai), (0x1003, 1, o_as), (0x2003, nad, o_ad0)] if has_ann else []) + [
             (0x2000, nc, o_cd0), (0x1000, 1, o_map)]
    data += struct.pack('<I', len(items))
    for t, n, o in items: data += struct.pack('<HHII', t, 0, n, o)

    body = bytearray()
    for o in sd_offs: body += struct.pack('<I', o)
    for t in types: body += struct.pack('<I', sidx[t])
    for r, ps in protos: body += struct.pack('<III', sidx[shorty(r, ps)], tidx[r], tl_offs[ps] if ps else 0)
    for _, c, n, t in flist: body += struct.pack('<HHI', tidx[c], tidx[t], sidx[n])
    for _, c, n, r, ps in mlist: body += struct.pack('<HHI', tidx[c], pidx[(r, ps)], sidx[n])
    for c in CLASSES:
        body += struct.pack('<8I', tidx[c['name']], 0x1, tidx[c['sup']], tl_offs[c['ifaces']] if c['ifaces'] else 0,
                            0xffffffff, ad_offs.get(c['name'], 0), cd_offs[c['name']], 0)
    assert 0x70 + len(body) == data_off
    size = data_off + len(data)
    hdr = bytearray(b'dex\n035\0') + bytes(24)
    hdr += struct.pack('<IIIIII', size, 0x70, 0x12345678, 0, 0, o_map)
    for n, o in [(ns, o_str), (nt, o_typ), (np_, o_pro), (nf, o_fld), (nm, o_met), (nc, o_cls), (len(data), data_off)]:
        hdr += struct.pack('<II', n, o)
    dex = bytearray(hdr + body + data)
    dex[12:32] = hashlib.sha1(dex[32:]).digest()
    dex[8:12] = struct.pack('<I', zlib.adler32(bytes(dex[12:])) & 0xffffffff)
    return bytes(dex)

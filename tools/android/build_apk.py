#!/usr/bin/env python3
"""Builds a signed APK without the Android SDK.

Contents: binary AndroidManifest.xml, hand-assembled classes.dex
(an Activity that shows a WebView with assets/index.html),
resources.arsc with one icon, APK Signature Scheme v2.
"""
import hashlib, struct, zlib, os, sys, datetime

import argparse
_ap = argparse.ArgumentParser()
_ap.add_argument('out', nargs='?')
_ap.add_argument('--pkg', default='com.piphopper.game')
_ap.add_argument('--label', default='Pip Hopper')
_ap.add_argument('--variant', default='full', choices=['full', 'basis'])
_ap.add_argument('--vcode', type=int, default=4)
_ap.add_argument('--level', type=int, default=7)
ARGS = _ap.parse_args()
PKG = ARGS.pkg
LABEL = ARGS.label
SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SRC))
GAME_DIR = os.path.join(ROOT, 'build')
OUT = ARGS.out or os.path.join(ROOT, 'build', 'PipHopper.apk')

# ---------------------------------------------------------------- DEX
def uleb(n):
    out = bytearray()
    while True:
        b = n & 0x7f; n >>= 7
        if n: out.append(b | 0x80)
        else: out.append(b); return bytes(out)

def build_dex():
    CLS = 'Lcom/skyhopper/game/MainActivity;'
    ACT = 'Landroid/app/Activity;'
    BUNDLE = 'Landroid/os/Bundle;'
    VIEW = 'Landroid/view/View;'
    CTX = 'Landroid/content/Context;'
    WV = 'Landroid/webkit/WebView;'
    WS = 'Landroid/webkit/WebSettings;'
    STR = 'Ljava/lang/String;'
    URL = 'file:///android_asset/index.html'
    meths = [
        (ACT, '<init>', 'V', ()),
        (ACT, 'onCreate', 'V', (BUNDLE,)),
        (ACT, 'setContentView', 'V', (VIEW,)),
        (CLS, '<init>', 'V', ()),
        (CLS, 'onCreate', 'V', (BUNDLE,)),
        (VIEW, 'setSystemUiVisibility', 'V', ('I',)),
        (WS, 'setDomStorageEnabled', 'V', ('Z',)),
        (WS, 'setJavaScriptEnabled', 'V', ('Z',)),
        (WV, '<init>', 'V', (CTX,)),
        (WV, 'getSettings', WS, ()),
        (WV, 'loadUrl', 'V', (STR,)),
    ]
    def shorty(ret, params):
        f = lambda t: 'L' if t[0] in 'L[' else t
        return f(ret) + ''.join(f(p) for p in params)

    types = set([CLS])
    strings = set([URL])
    for c, n, r, ps in meths:
        types.add(c); types.add(r); types.update(ps)
        strings.add(n); strings.add(shorty(r, ps))
    strings.update(types)
    # MUTF-8 sort == UTF-16 code unit sort; everything is ASCII here
    strings = sorted(strings, key=lambda s: s.encode('utf-16-be'))
    sidx = {s: i for i, s in enumerate(strings)}
    types = sorted(types, key=lambda t: sidx[t])
    tidx = {t: i for i, t in enumerate(types)}
    protos = sorted(set((r, ps) for _, _, r, ps in meths),
                    key=lambda p: (tidx[p[0]], [tidx[x] for x in p[1]]))
    pidx = {p: i for i, p in enumerate(protos)}
    meths = sorted(meths, key=lambda m: (tidx[m[0]], sidx[m[1]], pidx[(m[2], m[3])]))
    midx = {(c, n, r, ps): i for i, (c, n, r, ps) in enumerate(meths)}
    M = lambda c, n, r, ps: midx[(c, n, r, tuple(ps))]

    def invoke(op, m, regs):
        r = list(regs) + [0] * (5 - len(regs))
        C, D, E, F, G = r
        return [(len(regs) << 12) | (G << 8) | op, m, (F << 12) | (E << 8) | (D << 4) | C]

    # <init>: registers 1 (p0 = v0)
    init_insns = invoke(0x70, M(ACT, '<init>', 'V', ()), [0]) + [0x000e]
    # onCreate: registers 5, ins 2 -> p0 = v3 (this), p1 = v4 (bundle)
    oc = []
    oc += invoke(0x6f, M(ACT, 'onCreate', 'V', (BUNDLE,)), [3, 4])        # super.onCreate(b)
    oc += [(0 << 8) | 0x22, tidx[WV]]                                       # new-instance v0, WebView
    oc += invoke(0x70, M(WV, '<init>', 'V', (CTX,)), [0, 3])                # v0.<init>(this)
    oc += invoke(0x6e, M(WV, 'getSettings', WS, ()), [0])                   # v0.getSettings()
    oc += [(1 << 8) | 0x0c]                                                 # move-result-object v1
    oc += [(1 << 12) | (2 << 8) | 0x12]                                     # const/4 v2, 1
    oc += invoke(0x6e, M(WS, 'setJavaScriptEnabled', 'V', ('Z',)), [1, 2])
    oc += invoke(0x6e, M(WS, 'setDomStorageEnabled', 'V', ('Z',)), [1, 2])
    oc += [(2 << 8) | 0x13, 0x1706]                                         # const/16 v2, immersive flags
    oc += invoke(0x6e, M(VIEW, 'setSystemUiVisibility', 'V', ('I',)), [0, 2])
    oc += [(1 << 8) | 0x1a, sidx[URL]]                                      # const-string v1, url
    oc += invoke(0x6e, M(WV, 'loadUrl', 'V', (STR,)), [0, 1])
    oc += invoke(0x6e, M(ACT, 'setContentView', 'V', (VIEW,)), [3, 0])
    oc += [0x000e]                                                          # return-void

    def code_item(regs, ins, outs, insns):
        b = struct.pack('<HHHHII', regs, ins, outs, 0, 0, len(insns))
        b += struct.pack('<%dH' % len(insns), *insns)
        return b

    ns, nt, np_, nm = len(strings), len(types), len(protos), len(meths)
    off = 0x70
    string_ids_off = off; off += 4 * ns
    type_ids_off = off; off += 4 * nt
    proto_ids_off = off; off += 12 * np_
    method_ids_off = off; off += 8 * nm
    class_defs_off = off; off += 32
    data_off = off

    data = bytearray()
    def align4():
        while (data_off + len(data)) % 4: data.append(0)
    def here(): return data_off + len(data)

    # code items
    align4(); code_start = here()
    init_off = here(); data += code_item(1, 1, 1, init_insns); align4()
    oc_off = here(); data += code_item(5, 2, 2, oc)
    # type lists
    align4(); tl_start = here()
    tl_offs = {}
    tlists = sorted(set(ps for _, ps in protos if ps), key=lambda ps: [tidx[x] for x in ps])
    for ps in tlists:
        align4(); tl_offs[ps] = here()
        data += struct.pack('<I', len(ps)) + b''.join(struct.pack('<H', tidx[x]) for x in ps)
    # string data
    sd_start = here(); sd_offs = []
    for s in strings:
        sd_offs.append(here())
        data += uleb(len(s.encode('utf-16-le')) // 2) + s.encode('ascii') + b'\0'
    # class data
    cd_off = here()
    i_init = M(CLS, '<init>', 'V', ()); i_oc = M(CLS, 'onCreate', 'V', (BUNDLE,))
    data += uleb(0) + uleb(0) + uleb(1) + uleb(1)
    data += uleb(i_init) + uleb(0x10001) + uleb(init_off)
    data += uleb(i_oc) + uleb(0x4) + uleb(oc_off)
    # map list
    align4(); map_off = here()
    items = [
        (0x0000, 1, 0), (0x0001, ns, string_ids_off), (0x0002, nt, type_ids_off),
        (0x0003, np_, proto_ids_off), (0x0005, nm, method_ids_off), (0x0006, 1, class_defs_off),
        (0x2001, 2, code_start), (0x1001, len(tlists), tl_start), (0x2002, ns, sd_start),
        (0x2000, 1, cd_off), (0x1000, 1, map_off),
    ]
    data += struct.pack('<I', len(items))
    for t, n, o in items: data += struct.pack('<HHII', t, 0, n, o)

    body = bytearray()
    for o in sd_offs: body += struct.pack('<I', o)
    for t in types: body += struct.pack('<I', sidx[t])
    for r, ps in protos:
        body += struct.pack('<III', sidx[shorty(r, ps)], tidx[r], tl_offs.get(ps, 0) if ps else 0)
    for c, n, r, ps in meths:
        body += struct.pack('<HHI', tidx[c], pidx[(r, ps)], sidx[n])
    body += struct.pack('<IIIIIIII', tidx[CLS], 0x1, tidx[ACT], 0, 0xffffffff, 0, cd_off, 0)
    assert 0x70 + len(body) == data_off
    file_size = data_off + len(data)
    hdr = bytearray(b'dex\n035\0') + bytes(24)
    hdr += struct.pack('<IIIIII', file_size, 0x70, 0x12345678, 0, 0, map_off)
    hdr += struct.pack('<II', ns, string_ids_off) + struct.pack('<II', nt, type_ids_off)
    hdr += struct.pack('<II', np_, proto_ids_off) + struct.pack('<II', 0, 0)
    hdr += struct.pack('<II', nm, method_ids_off) + struct.pack('<II', 1, class_defs_off)
    hdr += struct.pack('<II', len(data), data_off)
    assert len(hdr) == 0x70
    dex = bytearray(hdr + body + data)
    dex[12:32] = hashlib.sha1(dex[32:]).digest()
    dex[8:12] = struct.pack('<I', zlib.adler32(bytes(dex[12:])) & 0xffffffff)
    return bytes(dex)

# ---------------------------------------------------------------- string pool (UTF-16)
def string_pool(strs):
    offs, blob = [], bytearray()
    for s in strs:
        offs.append(len(blob))
        u = s.encode('utf-16-le')
        blob += struct.pack('<H', len(u) // 2) + u + b'\0\0'
    while len(blob) % 4: blob.append(0)
    hsize = 28
    strings_start = hsize + 4 * len(strs)
    size = strings_start + len(blob)
    return (struct.pack('<HHIIIIII', 0x0001, hsize, size, len(strs), 0, 0, strings_start, 0)
            + b''.join(struct.pack('<I', o) for o in offs) + blob)

# ---------------------------------------------------------------- binary manifest
ANDROID_NS = 'http://schemas.android.com/apk/res/android'
ATTR_IDS = {
    'theme': 0x01010000, 'label': 0x01010001, 'icon': 0x01010002, 'name': 0x01010003,
    'exported': 0x01010010, 'screenOrientation': 0x0101001e, 'configChanges': 0x0101001f,
    'minSdkVersion': 0x0101020c, 'versionCode': 0x0101021b, 'versionName': 0x0101021c,
    'targetSdkVersion': 0x01010270,
}
T_REF, T_STR, T_DEC, T_HEX, T_BOOL = 0x01, 0x03, 0x10, 0x11, 0x12

def build_manifest():
    A = lambda name, t, v: (ANDROID_NS, name, t, v)
    tree = ('manifest', [A('versionCode', T_DEC, ARGS.vcode), A('versionName', T_STR, '1.0.' + str(ARGS.vcode)),
                         (None, 'package', T_STR, PKG)], [
        ('uses-sdk', [A('minSdkVersion', T_DEC, 24), A('targetSdkVersion', T_DEC, 34)], []),
        ('uses-permission', [A('name', T_STR, 'android.permission.VIBRATE')], []),
        ('application', [A('label', T_STR, LABEL), A('icon', T_REF, 0x7f010000)], [
            ('activity', [A('theme', T_REF, 0x01030007),           # Theme.NoTitleBar.Fullscreen
                          A('label', T_STR, LABEL),
                          A('name', T_STR, 'com.skyhopper.game.MainActivity'),
                          A('exported', T_BOOL, True),
                          A('screenOrientation', T_DEC, 1),         # portrait
                          A('configChanges', T_HEX, 0x04a0)], [
                ('intent-filter', [], [
                    ('action', [A('name', T_STR, 'android.intent.action.MAIN')], []),
                    ('category', [A('name', T_STR, 'android.intent.category.LAUNCHER')], []),
                ]),
            ]),
        ]),
    ])
    # attribute-name strings with resource ids first, in resmap order
    attr_names = sorted(ATTR_IDS, key=lambda k: ATTR_IDS[k])
    strs = list(attr_names)
    def add(s):
        if s not in strs: strs.append(s)
        return strs.index(s)
    add('android'); add(ANDROID_NS)
    def collect(node):
        tag, attrs, kids = node
        add(tag)
        for ns, n, t, v in attrs:
            add(n)
            if t == T_STR: add(v)
        for k in kids: collect(k)
    collect(tree)
    S = lambda s: strs.index(s)

    chunks = bytearray()
    chunks += string_pool(strs)
    resmap = b''.join(struct.pack('<I', ATTR_IDS[n]) for n in attr_names)
    chunks += struct.pack('<HHI', 0x0180, 8, 8 + len(resmap)) + resmap
    NONE = 0xffffffff
    line = [1]
    def ns_chunk(typ):
        return struct.pack('<HHIII', typ, 16, 24, line[0], NONE) + struct.pack('<II', S('android'), S(ANDROID_NS))
    chunks += ns_chunk(0x0100)
    def emit(node):
        tag, attrs, kids = node
        def key(a):
            return ATTR_IDS.get(a[1], 0x7fffffff) if a[0] else 0x7ffffffe
        attrs = sorted(attrs, key=key)
        ab = bytearray()
        for ns, n, t, v in attrs:
            raw = S(v) if t == T_STR else NONE
            if t == T_STR: data = S(v)
            elif t == T_BOOL: data = 0xffffffff if v else 0
            else: data = v
            ab += struct.pack('<IIIHBBI', S(ns) if ns else NONE, S(n), raw, 8, 0, t, data)
        ext = struct.pack('<IIHHHHHH', NONE, S(tag), 0x14, 0x14, len(attrs), 0, 0, 0)
        size = 16 + len(ext) + len(ab)
        chunks.extend(struct.pack('<HHIII', 0x0102, 16, size, line[0], NONE) + ext + ab)
        line[0] += 1
        for k in kids: emit(k)
        chunks.extend(struct.pack('<HHIII', 0x0103, 16, 24, line[0], NONE) + struct.pack('<II', NONE, S(tag)))
        line[0] += 1
    emit(tree)
    chunks += ns_chunk(0x0101)
    return struct.pack('<HHI', 0x0003, 8, 8 + len(chunks)) + bytes(chunks)

# ---------------------------------------------------------------- resources.arsc
ICON_PATH = 'res/drawable-xxxhdpi-v4/icon.png'
def build_arsc():
    gpool = string_pool([ICON_PATH])
    tpool = string_pool(['drawable'])
    kpool = string_pool(['icon'])
    # typeSpec
    spec = struct.pack('<HHIBBHI', 0x0202, 16, 16 + 4, 1, 0, 0, 1) + struct.pack('<I', 0x100)  # CONFIG_DENSITY
    # type with density config
    cfg = bytearray(64)
    struct.pack_into('<I', cfg, 0, 64)
    struct.pack_into('<H', cfg, 14, 640)      # xxxhdpi
    struct.pack_into('<H', cfg, 24, 4)        # -v4
    hsize = 20 + 64
    entries_start = hsize + 4
    entry = struct.pack('<HHI', 8, 0, 0) + struct.pack('<HBBI', 8, 0, 0x03, 0)
    typ = struct.pack('<HHIBBHII', 0x0201, hsize, entries_start + len(entry), 1, 0, 0, 1, entries_start)
    typ += bytes(cfg) + struct.pack('<I', 0) + entry
    name = PKG.encode('utf-16-le').ljust(256, b'\0')
    phsize = 288
    type_strings_off = phsize
    key_strings_off = phsize + len(tpool)
    body = tpool + kpool + spec + typ
    pkg = struct.pack('<HHII', 0x0200, phsize, phsize + len(body), 0x7f) + name
    pkg += struct.pack('<IIIII', type_strings_off, 1, key_strings_off, 1, 0)
    assert len(pkg) == phsize
    pkg += body
    tbl = gpool + pkg
    return struct.pack('<HHII', 0x0002, 12, 12 + len(tbl), 1) + tbl

# ---------------------------------------------------------------- zip
def dostime():
    d = datetime.datetime(2026, 12, 4, 12, 0, 0)
    return ((d.hour << 11) | (d.minute << 5) | (d.second // 2),
            ((d.year - 1980) << 9) | (d.month << 5) | d.day)

def build_zip(entries):
    """entries: list of (name, data, compress, align)."""
    t, d = dostime()
    out = bytearray(); cd = bytearray()
    for name, data, compress, align in entries:
        nb = name.encode()
        crc = zlib.crc32(data) & 0xffffffff
        if compress:
            co = zlib.compressobj(9, zlib.DEFLATED, -15); comp = co.compress(data) + co.flush(); method = 8
        else:
            comp = data; method = 0
        extra = b''
        if align:
            start = len(out) + 30 + len(nb)
            pad = (-start) % align
            extra = b'\0' * pad
        off = len(out)
        out += struct.pack('<IHHHHHIIIHH', 0x04034b50, 20, 0, method, t, d, crc, len(comp), len(data), len(nb), len(extra))
        out += nb + extra + comp
        if align: assert (off + 30 + len(nb) + len(extra)) % align == 0
        cd += struct.pack('<IHHHHHHIIIHHHHHII', 0x02014b50, 20, 20, 0, method, t, d, crc, len(comp), len(data),
                          len(nb), 0, 0, 0, 0, 0, off) + nb
    cd_off = len(out)
    eocd = struct.pack('<IHHHHIIH', 0x06054b50, 0, 0, len(entries), len(entries), len(cd), cd_off, 0)
    return bytes(out), bytes(cd), eocd

# ---------------------------------------------------------------- v2 signing
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding

def load_or_make_key():
    kp = os.path.join(SRC, 'signing_key.pem'); cp = os.path.join(SRC, 'signing_cert.der')
    if os.path.exists(kp) and os.path.exists(cp):
        key = serialization.load_pem_private_key(open(kp, 'rb').read(), None)
        return key, open(cp, 'rb').read()
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'Sky Hopper'),
                      x509.NameAttribute(NameOID.ORGANIZATION_NAME, 'Sky Hopper')])
    now = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now)
            .not_valid_after(now + datetime.timedelta(days=365 * 30)).sign(key, hashes.SHA256()))
    der = cert.public_bytes(serialization.Encoding.DER)
    open(kp, 'wb').write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                           serialization.NoEncryption()))
    open(cp, 'wb').write(der)
    return key, der

def lp(b): return struct.pack('<I', len(b)) + b

def chunk_digest(parts):
    chunks = []
    for p in parts:
        for i in range(0, len(p), 1 << 20):
            c = p[i:i + (1 << 20)]
            chunks.append(hashlib.sha256(b'\xa5' + struct.pack('<I', len(c)) + c).digest())
    return hashlib.sha256(b'\x5a' + struct.pack('<I', len(chunks)) + b''.join(chunks)).digest()

def sign_v2(content, cd, eocd):
    key, cert = load_or_make_key()
    ALG = 0x0103  # RSASSA-PKCS1-v1_5 with SHA2-256
    # For the digest, EOCD's CD offset must point at the signing block start (= len(content))
    eocd_d = bytearray(eocd); struct.pack_into('<I', eocd_d, 16, len(content))
    digest = chunk_digest([content, cd, bytes(eocd_d)])
    signed_data = lp(lp(struct.pack('<I', ALG) + lp(digest))) + lp(lp(cert)) + lp(b'')
    sig = key.sign(signed_data, padding.PKCS1v15(), hashes.SHA256())
    pub = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    signer = lp(signed_data) + lp(lp(struct.pack('<I', ALG) + lp(sig))) + lp(pub)
    v2 = lp(lp(signer))
    pair = struct.pack('<Q', 4 + len(v2)) + struct.pack('<I', 0x7109871a) + v2
    size = len(pair) + 8 + 16
    block = struct.pack('<Q', size) + pair + struct.pack('<Q', size) + b'APK Sig Block 42'
    eocd_f = bytearray(eocd); struct.pack_into('<I', eocd_f, 16, len(content) + len(block))
    return content + block + cd + bytes(eocd_f)

# ---------------------------------------------------------------- main
def main():
    import bundle; bundle.bundle()
    manifest = build_manifest()
    if ARGS.variant == 'full':
        import dexgen
        dex = dexgen.build(ARGS.level)
    else:
        dex = build_dex()          # exactly the native code of v1 (WebView only)
    arsc = build_arsc()
    icon = open(os.path.join(ROOT, 'icons', 'icon-192.png'), 'rb').read()
    entries = [
        ('AndroidManifest.xml', manifest, True, 0),
        ('classes.dex', dex, True, 0),
        ('resources.arsc', arsc, False, 4),
        (ICON_PATH, icon, False, 4),
    ]
    adir = os.path.join(GAME_DIR, 'android-assets')
    for root, _, files in sorted(os.walk(adir)):
        for fn in sorted(files):
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, adir).replace(os.sep, '/')
            entries.append(('assets/' + rel, open(full, 'rb').read(), True, 0))
    content, cd, eocd = build_zip(entries)
    apk = sign_v2(content, cd, eocd)
    open(OUT, 'wb').write(apk)
    for n, d in [('AndroidManifest.xml', manifest), ('classes.dex', dex), ('resources.arsc', arsc)]:
        open(os.path.join(GAME_DIR, 'out_' + n), 'wb').write(d)
    print('wrote', OUT, len(apk), 'bytes')

if __name__ == '__main__':
    main()

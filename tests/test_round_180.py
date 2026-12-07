"""Round 180 (1.1.12b15): a QR code to pair the phone (qr.py, no other library).

The user's choice (07.12): «давай може взагалі зробим відсканувати qr код». The code on the computer's screen opens
the app with the pairing code after #, and the app pairs by itself. A small reader here checks every code the way a
phone does: the format bits, the error correction of every block, then the text."""
import importlib.util
from pathlib import Path

import pytest

from lanterna import i18n, phoneapp, qr
from test_round_178 import _on, pa  # noqa: F401  (the fixture)

ROOT = Path(__file__).resolve().parents[1]
LINK = "https://mikybuilds.github.io/lanterna/app-test/#ABCDE-FGHJK"


def _exp():
    e, x = [], 1
    for _ in range(255):
        e.append(x)
        x = x << 1 ^ (0x11D if x & 0x80 else 0)
    return e


def read(m: list[list[bool]]) -> str:
    """Reads a QR code (byte mode, level M) as a phone would; fails on any wrong bit it can see."""
    n = len(m)
    ver = (n - 17) // 4
    assert n == ver * 4 + 17 and all(len(r) == n for r in m)
    # the finders in three corners
    for cx, cy in ((3, 3), (n - 4, 3), (3, n - 4)):
        for d in range(-3, 4):
            assert m[cy - 3][cx + d] and m[cy + 3][cx + d] and m[cy + d][cx - 3] and m[cy + d][cx + 3]
        assert m[cy][cx] and not m[cy - 2][cx]
    # the format, both copies the same and a valid BCH code word
    one = [m[i][8] for i in range(6)] + [m[7][8], m[8][8], m[8][7]] + [m[8][14 - i] for i in range(9, 15)]
    two = [m[8][n - 1 - i] for i in range(8)] + [m[n - 15 + i][8] for i in range(8, 15)]
    assert one == two
    bits = sum(b << i for i, b in enumerate(one)) ^ 0x5412
    data = bits >> 10
    rem = data
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    assert bits & 0x3FF == rem & 0x3FF and data >> 3 == 0          # level M
    mask = qr._MASKS[data & 7]
    fn = qr._Grid(ver)
    fn.patterns()
    # the data modules, two columns at a time from the right, up and down
    out, x, up = [], n - 1, True
    while x > 0:
        if x == 6:
            x -= 1
        ys = range(n - 1, -1, -1) if up else range(n)
        for y in ys:
            for xx in (x, x - 1):
                if not fn.fn[y][xx]:
                    out.append(m[y][xx] ^ mask(xx, y))
        x, up = x - 2, not up
    raw = qr._raw_modules(ver) // 8
    words = [int("".join("1" if b else "0" for b in out[i * 8:i * 8 + 8]), 2) for i in range(raw)]
    # back into blocks; every block's error correction must check out
    nb, ecc = qr._BLOCKS[ver], qr._ECC[ver]
    short_n, short_len = nb - raw % nb, raw // nb
    lens = [short_len if i < short_n else short_len + 1 for i in range(nb)]
    # data part first (the long blocks have one more), then the error correction part
    blocks = [[] for _ in range(nb)]
    k = 0
    for i in range(short_len - ecc + 1):
        for j in range(nb):
            if i < lens[j] - ecc:
                blocks[j].append(words[k])
                k += 1
    for i in range(ecc):
        for j in range(nb):
            blocks[j].append(words[k])
            k += 1
    assert k == raw
    e = _exp()
    for b in blocks:
        for r in range(ecc):
            s = 0
            for c in b:
                s = qr._gf_mul(s, e[r]) ^ c
            assert s == 0, "error correction doesn't check out"
    data_words = [w for b in blocks for w in b[:len(b) - ecc]]
    bits_s = "".join(f"{w:08b}" for w in data_words)
    assert bits_s[:4] == "0100"
    cnt = 8 if ver <= 9 else 16
    length = int(bits_s[4:4 + cnt], 2)
    body = bits_s[4 + cnt:4 + cnt + 8 * length]
    return bytes(int(body[i:i + 8], 2) for i in range(0, len(body), 8)).decode("utf-8")


@pytest.mark.parametrize("text", ["A", LINK, LINK + "?" + "x" * 40, "ї" * 50, "q" * 150, "w" * 210])
def test_every_code_reads_back(text):
    assert read(qr.matrix(text)) == text


def test_every_mask_reads_back():
    for k in range(8):
        ver, words = qr._bits(LINK)
        g = qr._Grid(ver)
        g.patterns()
        g.codewords(qr._interleave(ver, words))
        g.mask(k)
        g.format(k)
        assert read(g.m) == LINK, k


def test_the_pairing_link_is_a_small_code():
    m = qr.matrix(LINK)
    assert len(m) == 33                                  # version 4: big modules, easy for a camera
    assert qr.rows(LINK)[0] == "".join("1" if v else "0" for v in m[0])
    lines = qr.blocks(LINK).split("\n")
    assert len(lines) == (33 + 4 + 1) // 2 and all(len(x) == 37 for x in lines)
    with pytest.raises(ValueError):
        qr.matrix("x" * 300)


def test_opencv_reads_it_too():
    cv2 = pytest.importorskip("cv2")
    np = pytest.importorskip("numpy")
    m, s, b = qr.matrix(LINK), 8, 4
    n = len(m) + 2 * b
    img = np.full((n * s, n * s), 255, np.uint8)
    for y, row in enumerate(m):
        for x, v in enumerate(row):
            if v:
                img[(y + b) * s:(y + b + 1) * s, (x + b) * s:(x + b + 1) * s] = 0
    assert cv2.QRCodeDetector().detectAndDecode(img)[0] == LINK


def test_the_window_shows_a_code_only_while_one_waits(pa):  # noqa: F811
    api, cf, nt = pa
    st = _on(api)
    code = st["code"]
    link = api.phone_app.link(code.replace("-", ""))
    assert link == f"{phoneapp.SITE}#{code}&t=brave-lantern-words-here"       # the tunnel's name: no ntfy needed
    assert st["qr"] == qr.rows(link) and read([[c == "1" for c in r] for r in st["qr"]]) == link
    api.phone_app.code = ""
    assert api.phone_app.status()["qr"] == []
    api.phone_app.turn_off()
    assert api.phone_app.status()["qr"] == [] and api.phone_app.link("ABCDEFGHJK") == ""


def test_the_window_and_the_terminal_draw_it():
    js = (ROOT / "src/lanterna/ui/app.js").read_text("utf-8")
    assert "function qrSvg(rows)" in js and "qrSvg(st.qr)" in js
    assert 'fill="#fff"' in js and 'fill="#000"' in js            # dark on light, with a light border
    tui = (ROOT / "src/lanterna/tui.py").read_text("utf-8")
    assert 'id="paqr"' in tui and "qr.blocks(link)" in tui and '"black", "white"' in tui


def test_the_phone_pairs_from_the_link_and_forgets_the_code():
    js = (ROOT / "src/lanterna/phone_app/app.js").read_text("utf-8")
    assert "location.hash.slice(1)" in js
    assert 'history.replaceState(null, "", location.pathname + location.search)' in js
    assert "/^[a-z0-9-]{1,63}$/.test(name)" in js and '"https:" + "//" + name + ".trycloudflare.com"' in js
    i = js.index("async function start()")
    assert "cleanCode(linkCode)" in js[i:i + 400] and "pair(code)" in js[i:i + 400]


def test_the_new_words_are_in_every_language():
    key = "Scan this code with the phone's camera: the phone pairs by itself. Or do it by hand:"
    for lang in i18n.LANGS:
        if lang != "en":
            assert i18n.t(key, lang) != key, lang


def test_the_page_tool_still_builds(tmp_path):
    spec = importlib.util.spec_from_file_location("phone_app_site", ROOT / "tools" / "phone_app_site.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    assert "app.js" in m.build(tmp_path)

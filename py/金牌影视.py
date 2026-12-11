from __future__ import annotations
import hashlib
import json
import os
import re
import sys
import tempfile
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlencode, urlparse
import requests

try:
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
except Exception:
    pass
try:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
except ImportError:
    Cipher = algorithms = modes = None
try:
    from Crypto.Cipher import AES as CryptoAES
except ImportError:
    CryptoAES = None
try:
    from base.spider import Spider as _BaseSpider
except Exception:
    try:
        sys.path.append("..")
        from base.spider import Spider as _BaseSpider
    except Exception:
        class _BaseSpider:
            pass

if Cipher is not None:
    AES_BACKEND = "cryptography"
elif CryptoAES is not None:
    AES_BACKEND = "pycryptodome"
else:
    AES_BACKEND = "none"

SITE = "https://m.jiabaide.cn"
UA = "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36"
MEDIA_UA = UA
CATEGORY_TREE = [
    {"type_id": "1", "type_name": "电影"},
    {"type_id": "2", "type_name": "电视剧"},
    {"type_id": "3", "type_name": "综艺"},
    {"type_id": "4", "type_name": "动漫"},
    {"type_id": "88", "type_name": "短剧"},
]
LEGACY_TID = {}
QUALITY_ORDER = ("1080", "720", "540", "480", "360")
_CACHE_DIR = None
_CACHE_MAX_FILES = 8
_CACHE_MAX_BYTES = 400 * 1024 * 1024
_CACHE_MAX_AGE = 6 * 3600
_STREAM_PORT = 0


class _PureAES128:
    _S = (
        99,124,119,123,242,107,111,197,48,1,103,43,254,215,171,118,202,130,201,125,250,89,71,240,
        173,212,162,175,156,164,114,192,183,253,147,38,54,63,247,204,52,165,229,241,113,216,49,21,
        4,199,35,195,24,150,5,154,7,18,128,226,235,39,178,117,9,131,44,26,27,110,90,160,82,59,214,
        179,41,227,47,132,83,209,0,237,32,252,177,91,106,203,190,57,74,76,88,207,208,239,170,251,67,
        77,51,133,69,249,2,127,80,60,159,168,81,163,64,143,146,157,56,245,188,182,218,33,16,255,243,
        210,205,12,19,236,95,151,68,23,196,167,126,61,100,93,25,115,96,129,79,220,34,42,144,136,70,
        238,184,20,222,94,11,219,224,50,58,10,73,6,36,92,194,211,172,98,145,149,228,121,231,200,55,
        109,141,213,78,169,108,86,244,234,101,122,174,8,186,120,37,46,28,166,180,198,232,221,116,31,
        75,189,139,138,112,62,181,102,72,3,246,14,97,53,87,185,134,193,29,158,225,248,152,17,105,
        217,142,148,155,30,135,233,206,85,40,223,140,161,137,13,191,230,66,104,65,153,45,15,176,84,
        187,22
    )
    _RCON = (0x00,0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1B,0x36)

    def __init__(self, key):
        if len(key) != 16:
            raise ValueError("AES-128 only")
        self._rk = self._expand(key)

    def _expand(self, key):
        s = self._S
        w = list(key)
        for i in range(4, 44):
            t0, t1, t2, t3 = w[-4], w[-3], w[-2], w[-1]
            if i % 4 == 0:
                t0, t1, t2, t3 = s[t1], s[t2], s[t3], s[t0]
                t0 ^= self._RCON[i // 4]
            base = (i - 4) * 4
            w.extend((w[base] ^ t0, w[base + 1] ^ t1, w[base + 2] ^ t2, w[base + 3] ^ t3))
        return w

    @staticmethod
    def _xtime(a):
        return ((a << 1) ^ 0x1B) & 0xFF if (a & 0x80) else ((a << 1) & 0xFF)

    def encrypt_block(self, block):
        s = list(block)
        rk = self._rk
        for i in range(16):
            s[i] ^= rk[i]
        for rnd in range(1, 10):
            s = [self._S[b] for b in s]
            s = [s[0], s[5], s[10], s[15], s[4], s[9], s[14], s[3],
                 s[8], s[13], s[2], s[7], s[12], s[1], s[6], s[11]]
            for c in range(4):
                i = c * 4
                a, b, c0, d = s[i], s[i + 1], s[i + 2], s[i + 3]
                t = a ^ b ^ c0 ^ d
                u = a
                a ^= t ^ self._xtime(a ^ b)
                b ^= t ^ self._xtime(b ^ c0)
                c0 ^= t ^ self._xtime(c0 ^ d)
                d ^= t ^ self._xtime(d ^ u)
                s[i], s[i + 1], s[i + 2], s[i + 3] = a, b, c0, d
            off = rnd * 16
            for i in range(16):
                s[i] ^= rk[off + i]
        s = [self._S[b] for b in s]
        s = [s[0], s[5], s[10], s[15], s[4], s[9], s[14], s[3],
             s[8], s[13], s[2], s[7], s[12], s[1], s[6], s[11]]
        for i in range(16):
            s[i] ^= rk[160 + i]
        return bytes(s)

    def decrypt_block(self, block):
        def mul(a, b):
            p = 0
            for _ in range(8):
                if b & 1:
                    p ^= a
                hi = a & 0x80
                a = (a << 1) & 0xFF
                if hi:
                    a ^= 0x1B
                b >>= 1
            return p

        s = list(block)
        rk = self._rk
        for i in range(16):
            s[i] ^= rk[160 + i]
        for rnd in range(9, 0, -1):
            s = [s[0], s[13], s[10], s[7], s[4], s[1], s[14], s[11],
                 s[8], s[5], s[2], s[15], s[12], s[9], s[6], s[3]]
            s = [self._SI[b] for b in s]
            off = rnd * 16
            for i in range(16):
                s[i] ^= rk[off + i]
            for c in range(4):
                i = c * 4
                a, b, c0, d = s[i], s[i + 1], s[i + 2], s[i + 3]
                s[i] = mul(a, 0x0E) ^ mul(b, 0x0B) ^ mul(c0, 0x0D) ^ mul(d, 0x09)
                s[i + 1] = mul(a, 0x09) ^ mul(b, 0x0E) ^ mul(c0, 0x0B) ^ mul(d, 0x0D)
                s[i + 2] = mul(a, 0x0D) ^ mul(b, 0x09) ^ mul(c0, 0x0E) ^ mul(d, 0x0B)
                s[i + 3] = mul(a, 0x0B) ^ mul(b, 0x0D) ^ mul(c0, 0x09) ^ mul(d, 0x0E)
        s = [s[0], s[13], s[10], s[7], s[4], s[1], s[14], s[11],
             s[8], s[5], s[2], s[15], s[12], s[9], s[6], s[3]]
        s = [self._SI[b] for b in s]
        for i in range(16):
            s[i] ^= rk[i]
        return bytes(s)


_PureAES128._SI = tuple({v: i for i, v in enumerate(_PureAES128._S)}[i] for i in range(256))


def _aes_is_fast():
    return AES_BACKEND in ("cryptography", "pycryptodome")


def _pure_ctr_decrypt(key, counter, data):
    if not data:
        return b""
    counter = counter[:16].ljust(16, b"\0") if len(counter) >= 16 else counter.ljust(16, b"\0")
    aes = _PureAES128(key)
    ctr = int.from_bytes(counter, "big")
    out = bytearray()
    for offset in range(0, len(data), 16):
        ks = aes.encrypt_block(ctr.to_bytes(16, "big"))
        ctr = (ctr + 1) & ((1 << 128) - 1)
        chunk = data[offset:offset + 16]
        out.extend(c ^ k for c, k in zip(chunk, ks))
    return bytes(out)


def _pure_cbc_decrypt(key, iv, data):
    if not data:
        return b""
    if len(data) % 16:
        data = data[:len(data) - (len(data) % 16)]
    aes = _PureAES128(key)
    prev = (iv[:16] if len(iv) >= 16 else iv).ljust(16, b"\0")
    out = bytearray()
    for i in range(0, len(data), 16):
        block = data[i:i + 16]
        dec = aes.decrypt_block(block)
        out.extend(d ^ p for d, p in zip(dec, prev))
        prev = block
    return bytes(out)


def _aes_ctr_decrypt(key, counter, data):
    if AES_BACKEND == "cryptography":
        decryptor = Cipher(algorithms.AES(key), modes.CTR(counter)).decryptor()
        return decryptor.update(data) + decryptor.finalize()
    if AES_BACKEND == "pycryptodome":
        return CryptoAES.new(key, CryptoAES.MODE_CTR, nonce=b"", initial_value=counter).decrypt(data)
    return _pure_ctr_decrypt(key, counter, data)


def _aes_cbc_decrypt(key, iv, data):
    if AES_BACKEND == "cryptography":
        decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
        return decryptor.update(data) + decryptor.finalize()
    if AES_BACKEND == "pycryptodome":
        return CryptoAES.new(key, CryptoAES.MODE_CBC, iv).decrypt(data)
    return _pure_cbc_decrypt(key, iv, data)


def _cache_dir():
    global _CACHE_DIR
    if _CACHE_DIR and os.path.isdir(_CACHE_DIR):
        return _CACHE_DIR
    roots = (
        "/data/user/0/com.fongmi.android.oktv/cache",
        "/data/data/com.fongmi.android.oktv/cache",
        "/data/user/0/com.fongmi.android.tv/cache",
        "/data/data/com.fongmi.android.tv/cache",
        "/sdcard/Android/data/com.fongmi.android.oktv/cache",
        "/sdcard/Android/data/com.fongmi.android.tv/cache",
        "/sdcard/Download",
    )
    candidates = [os.path.join(root, "spider_cache") for root in roots]
    try:
        candidates.append(os.path.join(tempfile.gettempdir(), "spider_cache"))
    except Exception:
        pass
    try:
        candidates.append(os.path.join(os.getcwd(), "spider_cache"))
    except Exception:
        pass
    for path in candidates:
        try:
            os.makedirs(path, exist_ok=True)
            test = os.path.join(path, ".w")
            with open(test, "wb") as fh:
                fh.write(b"1")
            os.remove(test)
            _CACHE_DIR = path
            return path
        except Exception:
            continue
    _CACHE_DIR = tempfile.mkdtemp(prefix="spider_cache_")
    return _CACHE_DIR


def _get(url, headers=None, timeout=30, attempts=3):
    h = {"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"}
    if headers:
        h.update(headers)
    last = None
    for i in range(attempts):
        try:
            r = requests.get(url, headers=h, timeout=timeout)
            r.raise_for_status()
            r.encoding = r.encoding or "utf-8"
            if not r.text:
                raise RuntimeError("empty response")
            return r.text
        except Exception as err:
            last = err
            time.sleep(0.6 * (i + 1))
    raise RuntimeError("fetch failed: %s %s" % (url, last))


def _item(x):
    x = x or {}
    return {
        "vod_id": str(x.get("vod_id") or ""),
        "vod_name": str(x.get("vod_name") or ""),
        "vod_pic": str(x.get("vod_pic") or ""),
        "vod_remarks": str(x.get("vod_remarks") or ""),
        "vod_content": str(x.get("vod_content") or ""),
    }


_BASE = "https://m.jiabaide.cn"
_SIGN_KEY = "cb808529bae6b6be45ecfab29a4889bc"
_SESSION = requests.Session()
try:
    _SESSION.trust_env = False
    _SESSION.verify = False
except Exception:
    pass


def _api_get(path, params):
    t = str(int(time.time() * 1000))
    items = sorted((str(k), str(v)) for k, v in params.items())
    ps = "&".join("%s=%s" % (k, v) for k, v in items)
    sign = hashlib.sha1(hashlib.md5((ps + "&key=" + _SIGN_KEY + "&t=" + t).encode("utf-8")).hexdigest().encode("utf-8")).hexdigest()
    query = "&".join("%s=%s" % (k, quote(v, safe="")) for k, v in items)
    headers = {
        "User-Agent": UA,
        "Referer": _BASE + "/",
        "Accept": "application/json, text/plain, */*",
        "client-type": "3",
        "t": t,
        "sign": sign,
        "deviceId": str(uuid.uuid4()),
    }
    last = None
    for attempt in range(3):
        try:
            r = _SESSION.get(_BASE + path + "?" + query, headers=headers, timeout=20)
            r.raise_for_status()
            body = r.json()
            if not isinstance(body, dict) or "data" not in body:
                raise RuntimeError("bad api body")
            return body
        except Exception as err:
            last = err
            time.sleep(0.6 * (attempt + 1))
    raise RuntimeError("api failed: %s %s" % (path, last))


def _cards(rows):
    out = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        vid = row.get("vodId")
        name = row.get("vodName")
        if not vid or not name:
            continue
        out.append({
            "vod_id": str(vid),
            "vod_name": str(name),
            "vod_pic": str(row.get("vodPic") or ""),
            "vod_remarks": str(row.get("vodRemarks") or ""),
        })
    return out


def _split_token(token):
    parts = str(token or "").split("_", 1)
    vid = re.sub(r"\D", "", parts[0]) if parts else ""
    nid = re.sub(r"\D", "", parts[1]) if len(parts) > 1 else ""
    return vid, nid


def _episode_url(vid, nid):
    url = ""
    for attempt in range(2):
        try:
            data = _api_get("/api/mw-movie/anonymous/v2/video/episode/url", {"clientType": "3", "id": vid, "nid": nid})
            for item in (data.get("data") or {}).get("list") or []:
                candidate = str((item or {}).get("url") or "")
                if candidate.startswith("http"):
                    url = candidate
                    break
            if url:
                return url
        except Exception:
            url = ""
        time.sleep(0.4)
    return url


_MEDIA_CACHE = {}


def _resolve_media(token):
    entry = _MEDIA_CACHE.get(token)
    if entry:
        return entry
    vid, nid = _split_token(token)
    if not vid or not nid:
        return None
    url = _episode_url(vid, nid)
    if not url:
        return None
    header = {"User-Agent": UA, "Referer": _BASE + "/"}
    total = 0
    try:
        probe = dict(header)
        probe["Range"] = "bytes=0-0"
        r = _SESSION.get(url, headers=probe, timeout=15, allow_redirects=True)
        match = re.search(r"/(\d+)\s*$", str(r.headers.get("Content-Range") or ""))
        if match:
            total = int(match.group(1))
        elif str(r.headers.get("Content-Length") or "").isdigit():
            total = int(r.headers["Content-Length"])
    except Exception:
        total = 0
    if not total:
        return None
    entry = (url, header, total)
    _MEDIA_CACHE[token] = entry
    return entry


def _media_total(vid):
    entry = _resolve_media(str(vid or ""))
    return entry[2] if entry else 0


def _media_range(vid, start, end):
    entry = _resolve_media(str(vid or ""))
    if not entry:
        return b""
    url, header, total = entry
    end = min(end, total - 1)
    try:
        probe = dict(header)
        probe["Range"] = "bytes=%d-%d" % (start, end)
        r = _SESSION.get(url, headers=probe, timeout=30, allow_redirects=True)
        if r.status_code in (200, 206):
            return r.content
    except Exception:
        pass
    return b""


def _stream_params(path):
    parsed = urlparse(path)
    q = parse_qs(parsed.query)
    vid = (q.get("vid") or q.get("id") or [""])[0]
    if not vid:
        vid = parsed.path.rsplit("/", 1)[-1].split(".")[0]
    return {"vid": vid, "q": (q.get("q") or [""])[0]}


def _parse_range(value, total):
    text = str(value or "").strip().lower()
    if not text.startswith("bytes=") or not total:
        return None
    spec = text[6:].split(",")[0].strip()
    if "-" not in spec:
        return None
    left, right = spec.split("-", 1)
    if not left:
        if not right.isdigit():
            return None
        length = min(int(right), total)
        return (total - length, total - 1) if length else "unsatisfiable"
    if not left.isdigit():
        return None
    start = int(left)
    end = int(right) if right.isdigit() else total - 1
    end = min(end, total - 1)
    if start >= total or start > end:
        return "unsatisfiable"
    return start, end


class _StreamHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        return None

    def _fail(self, code, message):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(message)))
        self.send_header("Connection", "close")
        self.end_headers()
        try:
            self.wfile.write(message)
        except OSError:
            pass

    def do_HEAD(self):
        self._serve(False)

    def do_GET(self):
        self._serve(True)

    def _serve(self, body):
        route = urlparse(self.path).path
        if not route.endswith(".mp4"):
            self._fail(404, b"not found")
            return
        params = _stream_params(self.path)
        total = _media_total(params["vid"])
        if not params["vid"] or not total:
            self._fail(502, b"media session failed")
            return
        requested = _parse_range(self.headers.get("Range"), total)
        if requested == "unsatisfiable":
            self.send_response(416)
            self.send_header("Content-Range", "bytes */%d" % total)
            self.send_header("Content-Length", "0")
            self.send_header("Connection", "close")
            self.end_headers()
            return
        start, end = requested if requested else (0, total - 1)
        data = _media_range(params["vid"], start, end) if body else b""
        self.send_response(206 if requested else 200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(data)))
        if requested:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, total))
        self.end_headers()
        if body and data:
            try:
                self.wfile.write(data)
            except Exception:
                self.close_connection = True


def _start_stream_server():
    global _STREAM_PORT
    if _STREAM_PORT:
        return _STREAM_PORT
    for port in range(9990, 10000):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), _StreamHandler)
        except OSError:
            continue
        server.daemon_threads = True
        threading.Thread(target=server.serve_forever, daemon=True).start()
        _STREAM_PORT = port
        return port
    return 0


class Spider(_BaseSpider):
    def getName(self):
        return "金牌影视"

    def isVideoFormat(self, url):
        u = str(url or "").lower()
        return any(k in u for k in (".mp4", ".m3u8", "video_mp4", "mime_type=video"))

    def manualVideoCheck(self):
        return False

    def getDependence(self):
        return []

    def setExtendInfo(self, ext):
        return None

    def download(self, path, url):
        return ""

    def liveContent(self):
        return {}

    def isVPAYard(self, flag):
        return False

    def action(self, action):
        return ""

    def init(self, extend=""):
        global _BASE
        try:
            text = str(extend or "").strip()
            if text.startswith("{"):
                cfg = json.loads(text)
                host = str(cfg.get("host") or cfg.get("域名") or "").strip()
                if host.startswith("http"):
                    _BASE = host.rstrip("/")
            elif "://" in text:
                _BASE = text.rstrip("/")
        except Exception:
            pass
        return None

    def homeContent(self, filter):
        class_list = [
            {"type_id": c["type_id"], "type_name": c["type_name"]}
            for c in CATEGORY_TREE
        ]
        filters = {}
        for c in CATEGORY_TREE:
            groups = []
            source_groups = []
            if c.get("subcategories"):
                source_groups.append(c["subcategories"])
            source_groups.extend(c.get("groups", []))
            for g in source_groups:
                opts = [{"n": n, "v": v} for n, v in g.get("value", [])]
                if not opts:
                    continue
                values = [{"n": "全部", "v": ""}]
                values += opts
                groups.append({"key": g["key"], "name": g["name"], "value": values})
            filters[c["type_id"]] = groups
        return {"class": class_list, "filters": filters, "list": []}

    def homeVideoContent(self):
        rows = []
        try:
            data = _api_get("/api/mw-movie/anonymous/video/list", {"clientType": "3", "type1": "1", "pageNum": "1", "pageSize": "20"})
            rows = _cards((data.get("data") or {}).get("list"))
        except Exception:
            rows = []
        return {"list": rows}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            page = max(1, int(pg))
        except (TypeError, ValueError):
            page = 1
        raw = str(tid or "").strip()
        if "/" in raw:
            raw = raw.split("/", 1)[0]
        base = LEGACY_TID.get(raw, raw)
        if isinstance(extend, str) and extend:
            try:
                extend = json.loads(extend)
            except Exception:
                extend = {}
        rows = []
        try:
            data = _api_get("/api/mw-movie/anonymous/video/list", {"clientType": "3", "type1": base, "pageNum": str(page), "pageSize": "20"})
            rows = _cards((data.get("data") or {}).get("list"))
        except Exception:
            rows = []
        return {"page": page, "pagecount": 2147483647, "limit": 20, "total": 2147483647, "list": rows}

    def searchContent(self, key, quick=False, pg="1"):
        try:
            page = max(1, int(pg))
        except (TypeError, ValueError):
            page = 1
        rows = []
        try:
            data = _api_get("/api/mw-movie/anonymous/video/searchByWord", {"clientType": "3", "keyword": str(key or ""), "pageNum": str(page), "pageSize": "20"})
            rows = _cards(((data.get("data") or {}).get("result") or {}).get("list"))
        except Exception:
            rows = []
        return {"page": page, "pagecount": 2147483647, "limit": 20, "total": 2147483647, "list": rows}

    def detailContent(self, ids):
        sid = str(ids[0] if isinstance(ids, (list, tuple)) else ids)
        sid = sid.split("_", 1)[0]
        row = {
            "vod_id": sid,
            "vod_name": "",
            "vod_pic": "",
            "vod_year": "",
            "vod_area": "",
            "vod_director": "",
            "vod_actor": "",
            "vod_content": "",
            "vod_remarks": "",
            "vod_play_from": "",
            "vod_play_url": "",
        }
        try:
            data = _api_get("/api/mw-movie/anonymous/video/detail", {"id": sid})
            info = data.get("data") or {}
            name = str(info.get("vodName") or "")
            if name:
                eps = []
                for index, ep in enumerate(info.get("episodeList") or []):
                    nid = str(ep.get("nid") or "").strip()
                    if not nid:
                        continue
                    label = str(ep.get("name") or "").strip() or "第%d集" % (index + 1)
                    eps.append("%s$%s_%s" % (label, sid, nid))
                if eps:
                    row = {
                        "vod_id": str(info.get("vodId") or sid),
                        "vod_name": name,
                        "vod_pic": str(info.get("vodPic") or ""),
                        "vod_year": str(info.get("vodYear") or ""),
                        "vod_area": "",
                        "vod_director": str(info.get("vodDirector") or ""),
                        "vod_actor": str(info.get("vodActor") or ""),
                        "vod_content": str(info.get("vodContent") or ""),
                        "vod_remarks": str(info.get("vodRemarks") or ""),
                        "vod_play_from": "金牌影院",
                        "vod_play_url": "#".join(eps),
                    }
        except Exception:
            pass
        return {"list": [row]}

    def _extract_direct(self, flag, id):
        vid, nid = _split_token(id)
        if not vid or not nid:
            return "", {}
        url = _episode_url(vid, nid)
        if not url:
            return "", {}
        return url, {"User-Agent": UA, "Referer": _BASE + "/"}

    def playerContent(self, flag, id, vipFlags=None):
        direct = ""
        direct_header = {}
        try:
            direct, direct_header = self._extract_direct(flag, id)
        except Exception:
            direct, direct_header = "", {}
        direct = str(direct or "").strip()
        if direct.startswith(("http://", "https://")):
            header = {"User-Agent": MEDIA_UA}
            if isinstance(direct_header, dict):
                header.update(direct_header)
            return {
                "parse": 0,
                "jx": 0,
                "playUrl": "",
                "url": direct,
                "header": header,
            }
        proxy = ""
        try:
            if hasattr(self, "getProxyUrl"):
                proxy = (self.getProxyUrl() or "").strip()
        except Exception:
            proxy = ""
        if proxy:
            sep = "&" if "?" in proxy else "?"
            return {
                "parse": 0,
                "jx": 0,
                "playUrl": "",
                "url": proxy + sep + urlencode({"id": str(id), "q": "1080"}),
                "header": {"User-Agent": MEDIA_UA},
            }
        port = 0
        try:
            port = _start_stream_server()
        except Exception:
            port = 0
        if port:
            return {
                "parse": 0,
                "jx": 0,
                "playUrl": "",
                "url": "http://127.0.0.1:%d/stream.mp4?%s" % (port, urlencode({"vid": str(id), "q": "1080"})),
                "header": {"User-Agent": UA},
            }
        return {
            "parse": 1,
            "jx": 0,
            "playUrl": "",
            "url": SITE + "/",
            "header": {"User-Agent": UA},
        }

    def proxy(self, param):
        return self.localProxy(param)

    def localProxy(self, param):
        param = param or {}
        vid = str(param.get("vid") or param.get("id") or param.get("mediaId") or "").strip()
        if not vid:
            for key, value in param.items():
                text = str(value or "").strip()
                if text.isdigit() and len(text) >= 10:
                    vid = text
                    break
        if not vid:
            return [400, "text/plain; charset=utf-8", b"missing vid"]
        return [500, "text/plain; charset=utf-8", b"media source not implemented"]



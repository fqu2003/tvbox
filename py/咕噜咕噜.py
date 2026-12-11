# -*- coding: utf-8 -*-
# 咕噜咕噜 (Gulu) TVBox .py 站源
# 来源: https://glacat.com/cy-api (初忆 api.json, 站点 cy_gulu / csp_Gulu)
# 反编译 spider.jar 中的 com.github.catvod.spider.Gulu, 用 Python 复现其私有协议
#
# 协议 (已实测打通):
#   主 API: http://103.45.132.22:19987/app/bn/v2 (Content-Type: application/x-protobuf)
#   1) 握手 ECDH P-256: 客户端生成临时密钥对, 把公钥 + "1.0.0" + {1:1,2:1,3:1} 打包成
#      protobuf, zlib 压缩后用 AES-CBC 加密 (key = 32 位随机 hex 字符串, iv = 16 随机字节),
#      base64 后 POST, 头 x-handshake-key: <32位hex>。响应同样 AES-CBC + zlib + base64,
#      解出 sessionId 与服务端公钥, ECDH 得共享密钥, 再
#      sessionKey = HMAC(HMAC(sessionId, shared), "v2-session\x01")。
#   2) 业务请求: 内层 protobuf {1:rid, 2:i2, 3:code, 4:deviceId, 5:b"", 6:body, 7:rid},
#      zlib 原始 deflate 后 AES-GCM 加密 (nonce 12 字节), 外层 protobuf {1:rid, 2:密文},
#      头 X-Session-Id: <sessionId>。响应外层 field 2 解密后得内层 {2:状态, 3:错误, 4:负载}。
#   3) 业务 code: 0=boot, 66=feed(首页/分类), 62=详情, 61=搜索(2800ms 限速), 69=服务端解析。
#   4) 播放: 详情里的播放地址是密文 (如 CO4K_ / xfy- / covip_ 前缀), 用 boot 下发的解析
#      API (parseApi) GET <模板> + urlEncode(密文) 换出直链; 换不出时走服务端解析 code 69。
#
# 实测状态 (2026-12-08, 沙盒):
#   握手 + boot + code66 均通; 首页/分类/详情/搜索均拿到真实数据。
#   播放: 新咕噜4K(xfy-) 解析线实测通 (换出 m.php 直链, HEAD 200)。
#   注意: 咖啡4K(CO4K) 解析服务报"套餐已过期"; 咖啡(coffee.1ljx.com) 解析报"IP 未授权"
#   (沙盒出口 IP 不在白名单, 用户家宽 IP 可能可用)。源里播放会按线路依次尝试多个解析接口。
#
# 配置: {"type": 3, "api": "gulu.py"}

import json
import time
import base64
import hashlib
import hmac as hmac_mod
import random
import re
import zlib
import urllib.request
import urllib.error
import urllib.parse

from base.spider import Spider as BaseSpider

# ================= 纯 Python 加密 (无第三方库, TVBox 内置 Python 可用) =================
# ================= AES =================
_SBOX = [
0x63,0x7c,0x77,0x7b,0xf2,0x6b,0x6f,0xc5,0x30,0x01,0x67,0x2b,0xfe,0xd7,0xab,0x76,
0xca,0x82,0xc9,0x7d,0xfa,0x59,0x47,0xf0,0xad,0xd4,0xa2,0xaf,0x9c,0xa4,0x72,0xc0,
0xb7,0xfd,0x93,0x26,0x36,0x3f,0xf7,0xcc,0x34,0xa5,0xe5,0xf1,0x71,0xd8,0x31,0x15,
0x04,0xc7,0x23,0xc3,0x18,0x96,0x05,0x9a,0x07,0x12,0x80,0xe2,0xeb,0x27,0xb2,0x75,
0x09,0x83,0x2c,0x1a,0x1b,0x6e,0x5a,0xa0,0x52,0x3b,0xd6,0xb3,0x29,0xe3,0x2f,0x84,
0x53,0xd1,0x00,0xed,0x20,0xfc,0xb1,0x5b,0x6a,0xcb,0xbe,0x39,0x4a,0x4c,0x58,0xcf,
0xd0,0xef,0xaa,0xfb,0x43,0x4d,0x33,0x85,0x45,0xf9,0x02,0x7f,0x50,0x3c,0x9f,0xa8,
0x51,0xa3,0x40,0x8f,0x92,0x9d,0x38,0xf5,0xbc,0xb6,0xda,0x21,0x10,0xff,0xf3,0xd2,
0xcd,0x0c,0x13,0xec,0x5f,0x97,0x44,0x17,0xc4,0xa7,0x7e,0x3d,0x64,0x5d,0x19,0x73,
0x60,0x81,0x4f,0xdc,0x22,0x2a,0x90,0x88,0x46,0xee,0xb8,0x14,0xde,0x5e,0x0b,0xdb,
0xe0,0x32,0x3a,0x0a,0x49,0x06,0x24,0x5c,0xc2,0xd3,0xac,0x62,0x91,0x95,0xe4,0x79,
0xe7,0xc8,0x37,0x6d,0x8d,0xd5,0x4e,0xa9,0x6c,0x56,0xf4,0xea,0x65,0x7a,0xae,0x08,
0xba,0x78,0x25,0x2e,0x1c,0xa6,0xb4,0xc6,0xe8,0xdd,0x74,0x1f,0x4b,0xbd,0x8b,0x8a,
0x70,0x3e,0xb5,0x66,0x48,0x03,0xf6,0x0e,0x61,0x35,0x57,0xb9,0x86,0xc1,0x1d,0x9e,
0xe1,0xf8,0x98,0x11,0x69,0xd9,0x8e,0x94,0x9b,0x1e,0x87,0xe9,0xce,0x55,0x28,0xdf,
0x8c,0xa1,0x89,0x0d,0xbf,0xe6,0x42,0x68,0x41,0x99,0x2d,0x0f,0xb0,0x54,0xbb,0x16]
_INV_SBOX = [0]*256
for _i, _v in enumerate(_SBOX):
    _INV_SBOX[_v] = _i
_RCON = [0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0x1b,0x36]

def _xtime(a):
    a &= 0xff
    return ((a << 1) ^ 0x1b) & 0xff if (a & 0x80) else (a << 1)

def _mul(a, b):
    r = 0
    while b:
        if b & 1:
            r ^= a
        a = _xtime(a)
        b >>= 1
    return r

def _expand_key(key):
    Nk = len(key) // 4
    Nr = Nk + 6
    w = [list(key[i*4:(i+1)*4]) for i in range(Nk)]
    for i in range(Nk, 4*(Nr+1)):
        t = list(w[i-1])
        if i % Nk == 0:
            t = t[1:] + t[:1]
            t = [_SBOX[x] for x in t]
            t[0] ^= _RCON[i//Nk - 1]
        elif Nk > 6 and i % Nk == 4:
            t = [_SBOX[x] for x in t]
        w.append([w[i-Nk][j] ^ t[j] for j in range(4)])
    # round keys: list of 4x4 byte matrices (column-major state)
    rk = []
    for r in range(Nr+1):
        rk.append([w[4*r+c] for c in range(4)])
    return rk, Nr

def _add_rk(state, rk):
    for c in range(4):
        for r in range(4):
            state[r][c] ^= rk[c][r]

def _sub(state, inv=False):
    box = _INV_SBOX if inv else _SBOX
    for r in range(4):
        for c in range(4):
            state[r][c] = box[state[r][c]]

def _shift(state, inv=False):
    for r in range(1, 4):
        row = [state[r][c] for c in range(4)]
        if not inv:
            row = row[r:] + row[:r]
        else:
            row = row[-r:] + row[:-r]
        for c in range(4):
            state[r][c] = row[c]

def _mix(state, inv=False):
    for c in range(4):
        a = [state[r][c] for r in range(4)]
        if not inv:
            state[0][c] = _mul(a[0],2) ^ _mul(a[1],3) ^ a[2] ^ a[3]
            state[1][c] = a[0] ^ _mul(a[1],2) ^ _mul(a[2],3) ^ a[3]
            state[2][c] = a[0] ^ a[1] ^ _mul(a[2],2) ^ _mul(a[3],3)
            state[3][c] = _mul(a[0],3) ^ a[1] ^ a[2] ^ _mul(a[3],2)
        else:
            state[0][c] = _mul(a[0],14) ^ _mul(a[1],11) ^ _mul(a[2],13) ^ _mul(a[3],9)
            state[1][c] = _mul(a[0],9) ^ _mul(a[1],14) ^ _mul(a[2],11) ^ _mul(a[3],13)
            state[2][c] = _mul(a[0],13) ^ _mul(a[1],9) ^ _mul(a[2],14) ^ _mul(a[3],11)
            state[3][c] = _mul(a[0],11) ^ _mul(a[1],13) ^ _mul(a[2],9) ^ _mul(a[3],14)

def _aes_block_encrypt(key, block):
    rk, Nr = _expand_key(key)
    s = [[block[4*c+r] for c in range(4)] for r in range(4)]
    _add_rk(s, rk[0])
    for rnd in range(1, Nr):
        _sub(s); _shift(s); _mix(s); _add_rk(s, rk[rnd])
    _sub(s); _shift(s); _add_rk(s, rk[Nr])
    return bytes(s[r][c] for c in range(4) for r in range(4))

def _aes_block_decrypt(key, block):
    rk, Nr = _expand_key(key)
    s = [[block[4*c+r] for c in range(4)] for r in range(4)]
    _add_rk(s, rk[Nr])
    for rnd in range(Nr-1, 0, -1):
        _shift(s, inv=True); _sub(s, inv=True); _add_rk(s, rk[rnd]); _mix(s, inv=True)
    _shift(s, inv=True); _sub(s, inv=True); _add_rk(s, rk[0])
    return bytes(s[r][c] for c in range(4) for r in range(4))

def aes_cbc_encrypt(key, iv, data):
    out = bytearray()
    prev = iv
    for i in range(0, len(data), 16):
        blk = bytes(data[i+j] ^ prev[j] for j in range(16))
        enc = _aes_block_encrypt(key, blk)
        out += enc
        prev = enc
    return bytes(out)

def aes_cbc_decrypt(key, iv, data):
    out = bytearray()
    prev = iv
    for i in range(0, len(data), 16):
        blk = data[i:i+16]
        dec = _aes_block_decrypt(key, blk)
        out += bytes(dec[j] ^ prev[j] for j in range(16))
        prev = blk
    return bytes(out)

def aes_ctr_crypt(key, nonce12, counter0, data):
    # GCM CTR: J0 = nonce(12) || 0x00000001, counter 从 2 开始
    out = bytearray()
    ctr = counter0
    for i in range(0, len(data), 16):
        cb = nonce12 + ctr.to_bytes(4, 'big')
        ks = _aes_block_encrypt(key, cb)
        chunk = data[i:i+16]
        out += bytes(chunk[j] ^ ks[j] for j in range(len(chunk)))
        ctr += 1
    return bytes(out)

def _ghash(h, data):
    # data 长度须为 16 的倍数
    y = 0
    hint = int.from_bytes(h, 'big')
    R = 0xe1000000000000000000000000000000
    for i in range(0, len(data), 16):
        blk = int.from_bytes(data[i:i+16], 'big')
        y ^= blk
        # GF(2^128) 乘法 (GCM 规范: 从最高位到最低位)
        z = 0
        v = hint
        x = y
        for i in range(128):
            if (x >> (127 - i)) & 1:
                z ^= v
            if v & 1:
                v = (v >> 1) ^ R
            else:
                v >>= 1
        y = z
    return y

def _gcm_tag(key, nonce12, ciphertext, aad=b""):
    h = _aes_block_encrypt(key, b"\x00"*16)
    def pad16(b):
        r = len(b) % 16
        return b + (b"\x00"*(16-r) if r else b"")
    s = pad16(aad) + pad16(ciphertext)
    s += (len(aad)*8).to_bytes(8, 'big') + (len(ciphertext)*8).to_bytes(8, 'big')
    y = _ghash(h, s)
    j0 = nonce12 + b"\x00\x00\x00\x01"
    s0 = _aes_block_encrypt(key, j0)
    tag = (y ^ int.from_bytes(s0, 'big')).to_bytes(16, 'big')
    return tag

def aes_gcm_encrypt(key, nonce12, plaintext, aad=b""):
    ct = aes_ctr_crypt(key, nonce12, 2, plaintext)
    tag = _gcm_tag(key, nonce12, ct, aad)
    return ct + tag

def aes_gcm_decrypt(key, nonce12, ct_with_tag, aad=b""):
    ct, tag = ct_with_tag[:-16], ct_with_tag[-16:]
    expect = _gcm_tag(key, nonce12, ct, aad)
    if expect != tag:
        raise ValueError("GCM tag 不匹配")
    return aes_ctr_crypt(key, nonce12, 2, ct)

# ================= P-256 ECDH =================
_P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
_A = _P - 3
_B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
_Gx = 0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296
_Gy = 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5
_N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551

def _ec_add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    x1, y1 = p1; x2, y2 = p2
    if x1 == x2 and (y1 + y2) % _P == 0:
        return None
    if p1 == p2:
        lam = (3*x1*x1 + _A) * pow(2*y1, _P-2, _P) % _P
    else:
        lam = (y2 - y1) * pow(x2 - x1, _P-2, _P) % _P
    x3 = (lam*lam - x1 - x2) % _P
    y3 = (lam*(x1 - x3) - y1) % _P
    return (x3, y3)

def _ec_mul(k, point):
    r = None
    add = point
    while k:
        if k & 1:
            r = _ec_add(r, add)
        add = _ec_add(add, add)
        k >>= 1
    return r

def ecdh_keypair():
    import secrets
    d = secrets.randbelow(_N - 1) + 1
    pub = _ec_mul(d, (_Gx, _Gy))
    return d, pub

def ecdh_shared(priv_d, peer_x, peer_y):
    pt = _ec_mul(priv_d, (peer_x, peer_y))
    if pt is None:
        raise ValueError("ECDH 失败")
    return pt[0].to_bytes(32, 'big')

def ec_pub_bytes(pub):
    return b"\x04" + pub[0].to_bytes(32, 'big') + pub[1].to_bytes(32, 'big')

# ================= HMAC =================
def hmac_sha256(key, msg):
    return _hmac.new(key, msg, hashlib.sha256).digest()

# ================= 常量 =================
API_URL = "http://103.45.132.22:19987/app/bn/v2"
UA = "Dalvik/2.1.0 (Linux; U; Android 11; Pixel 4)"
APP_VERSIONS = [("2.9.0", "290"), ("2.8.1", "281"), ("3.1.0", "310")]  # 2026-12-08: 2.3.0/2.4.0/2.8.0/3.0.0 已被服务端以 4612 拒绝, 改用实测可用的版本
PKG = "com.jymqfh.xee"
APP_NAME = "咕噜咕噜"

CATEGORIES = [
    ("1", "推荐"),
    ("2", "电影"),
    ("3", "剧集"),
    ("5", "短剧"),
    ("6", "动漫"),
    ("7", "综艺"),
]

# type_id -> [默认 feed, [[feed值, 显示名], ...]] (筛选 "榜单" 的选项)
CHANNEL_CONF = {
    "1": ["48", [["48", "今日最受欢迎"]]],
    "2": ["2", [["2", "全部"], ["50", "今日热门"], ["79", "海外上升榜"], ["65", "豆瓣Top250"]]],
    "3": ["3", [["3", "全部"], ["55", "今日热门"], ["67", "美剧人气榜"], ["68", "韩剧热播榜"], ["69", "日剧热度榜"]]],
    "5": ["61", [["61", "今日热门"]]],
    "6": ["59", [["59", "今日热门"], ["72", "日漫人气榜"], ["73", "少儿必看榜"]]],
    "7": ["57", [["57", "今日热门"], ["75", "海外综艺榜"]]],
}
LEGACY_MAP = {
    "movie": "2", "tv": "3", "variety": "7", "anime": "6", "short": "5",
    "doc": "6", "cn": "3", "hk": "3", "tw": "3", "us": "3", "kr": "3",
    "jp": "3", "th": "3", "uk": "3", "ru": "3",
    "c1": "2", "c2": "3", "c3": "7", "c4": "6", "c5": "5",
}
# 播放组名 -> 显示名
LINE_NAMES = {
    "dyttm3u8": "电影天堂", "bfzym3u8": "暴风资源", "lzm3u8": "量子资源",
    "ffm3u8": "非凡资源", "qq": "腾讯视频", "qiyi": "爱奇艺", "youku": "优酷",
    "mgtv": "芒果TV", "newxfyun": "咕噜4K", "xfyun": "咕噜4K二线",
    "CO4K": "咖啡4K超清", "jplink": "金牌极速", "rose": "玫瑰4K",
    "NBY": "蚂蚁资源", "qsvip": "旋风VIP", "qingshan": "青山资源",
    "JD4K": "鲸宝4K", "iyf4k": "爱壹帆4K", "pylg": "片源LG",
    "covip": "咖啡VIP", "bilibili": "哔哩哔哩",
}
# 密文前缀 -> 解析接口名
CIPHER_API = {
    "CO4K_": "咖啡4K", "rose_": "咖啡4K", "NBY-": "蚂蚁",
    "qsvip-": "熊出没", "qingshan-": "熊出没", "JP-": "旋风金牌",
    "xfy-": "新咕噜4K", "JD-": "鲸澜解析",
}
# 播放源 flag -> 解析接口名
FLAG_API = {
    "咕噜4K": "新咕噜4K", "咕噜4K二线": "咕噜4K总接口", "玫瑰4K": "咖啡4K",
    "咖啡4K": "咖啡4K", "金牌极速": "旋风金牌", "蚂蚁资源": "蚂蚁",
    "旋风VIP": "熊出没", "青山资源": "熊出没", "鲸宝4K": "鲸澜解析",
}
# 解析接口名 -> 兜底模板 (boot 下发的优先, 拿不到时用这里)
API_FALLBACK = {
    "咖啡4K": "https://co4k.1ljx.com:32010/api/?key=6db7285d-c228-4cee-918e-67a01ef7c3f8&url=",
    "蚂蚁": "https://api.nbyjson.top:7788/api/?key=8LJohkjTZHC2F9ct48&url=",
    "熊出没": "https://jf.hxx2023.cc/api?key=Uw5rZokFSAywqcLN&url=",
    "旋风金牌": "http://111.170.58.215:4470/api.php?id=",
    "咕噜金牌": "http://111.170.58.215:4470/api.php?id=",
    "鲸澜解析": "https://jiexi.jdyx.pro/api/?key=8a94da668d980bae94fbc8dd3fd115ce&url=",
    "咕噜4K总接口": "https://xfyvideochandi.online/p.php?id=",
    "新咕噜4K": "http://172.247.189.48:7788/dsxt/api.php?user=xt&key=969632c8da19b3ef8c56e5b51011d5e0&j=19227eae77225a30&url=",
    "咕噜4K": "http://172.247.189.48:7788/dsxt/api.php?user=xt&key=e1234a9df0358c6d78f20721a1b7b055&j=b8582063bca37121&url=",
}
# 播放优先尝试的解析接口 (实测 xfy 最稳, 放前面)
PARSE_TRY_ORDER = ["新咕噜4K", "咖啡4K", "咖啡", "咖啡VIP", "咕噜4K总接口", "蚂蚁", "熊出没", "鲸澜解析"]

# ================= protobuf =================
def _varint(n):
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)

def _tag(field, wire):
    return _varint((field << 3) | wire)

def pb_varint(field, val):
    return _tag(field, 0) + _varint(val)

def pb_bytes(field, data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    return _tag(field, 2) + _varint(len(data)) + data

def _read_varint(data, i):
    val = 0
    shift = 0
    while True:
        if i >= len(data):
            return None, i
        b = data[i]
        i += 1
        val |= (b & 0x7F) << shift
        if not (b & 0x80):
            break
        shift += 7
        if shift > 63:
            return None, i
    return val, i

def pb_parse(data):
    res = {}
    i = 0
    while i < len(data):
        t, i = _read_varint(data, i)
        if t is None:
            break
        field, wire = t >> 3, t & 7
        if wire == 0:
            v, i = _read_varint(data, i)
            if v is None:
                break
            res.setdefault(field, []).append(v)
        elif wire == 2:
            ln, i = _read_varint(data, i)
            if ln is None or i + ln > len(data):
                break
            res.setdefault(field, []).append(data[i:i + ln])
            i += ln
        elif wire == 1:
            res.setdefault(field, []).append(data[i:i + 8])
            i += 8
        elif wire == 5:
            res.setdefault(field, []).append(data[i:i + 4])
            i += 4
        else:
            break
    return res

def _f_bytes(m, f):
    for x in m.get(f, []):
        if isinstance(x, bytes):
            return x
    return None

def _f_int(m, f, default=0):
    for x in m.get(f, []):
        if isinstance(x, int):
            return x
    return default

def _f_str(m, f, default=""):
    b = _f_bytes(m, f)
    if b is None:
        return default
    try:
        return b.decode("utf-8")
    except Exception:
        return default

def _f_list_bytes(m, f):
    return [x for x in m.get(f, []) if isinstance(x, bytes)]

# ================= HTTP =================
def _http_post(url, body, headers, timeout=25):
    req = urllib.request.Request(url, data=body, method="POST")
    for k, v in headers.items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read()
        except Exception:
            return e.code, b""
    except Exception as e:
        raise

def _http_get(url, timeout=20):
    req = urllib.request.Request(url, method="GET")
    req.add_header("User-Agent", UA)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        try:
            return e.code, e.read()
        except Exception:
            return e.code, b""
    except Exception:
        return 0, b""

# ================= 客户端 =================
class GuluClient:
    def __init__(self):
        self.app_version, self.version_code = APP_VERSIONS[0]
        self.device_id = "".join(random.choice("0123456789abcdef") for _ in range(16))
        self.session_id = ""
        self.session_key = b""
        self.last_rid = 0
        self.last_m61 = 0
        self.booted = False
        self.parse_apis = {}      # name -> url template (boot 下发)
        self.parse_api_ids = {}   # name -> id (boot 下发)
        self.last_error = ""

    # ---- 基础 ----
    def _random_hex(self, nbytes):
        return "".join(random.choice("0123456789abcdef") for _ in range(nbytes * 2))

    def _raw_post(self, body, extra_headers, timeout=25):
        headers = {
            "User-Agent": UA,
            "Content-Type": "application/x-protobuf",
            "X-Player-Page-Protection": "1",
            "Accept-Encoding": "gzip",
        }
        headers.update(extra_headers)
        status, resp = _http_post(API_URL, body, headers, timeout=timeout)
        if status < 200 or status >= 300:
            raise Exception("HTTP %d: %s" % (status, resp[:200].decode("utf-8", "replace")))
        return resp

    # ---- 握手 ----
    def handshake(self):
        priv_d, pub = ecdh_keypair()
        pubkey = ec_pub_bytes(pub)
        hs = (pb_bytes(1, pubkey) + pb_bytes(2, "1.0.0")
              + pb_bytes(3, pb_varint(1, 1) + pb_varint(2, 1) + pb_varint(3, 1)))
        rand_hex = self._random_hex(16)
        key = rand_hex.encode("utf-8")
        iv = bytes(random.getrandbits(8) for _ in range(16))
        comp = zlib.compress(hs, 4)
        pad = 16 - (len(comp) % 16)
        comp += bytes([pad]) * pad
        ct = aes_cbc_encrypt(key, iv, comp)
        body_b64 = base64.b64encode(iv + ct).decode()
        resp = self._raw_post(body_b64.encode("utf-8"), {"x-handshake-key": rand_hex})
        resp_bytes = base64.b64decode(resp.decode("utf-8"))
        if len(resp_bytes) < 32:
            raise Exception("invalid handshake response")
        iv2, ct2 = resp_bytes[:16], resp_bytes[16:]
        pt = aes_cbc_decrypt(key, iv2, ct2)
        pt = pt[:-pt[-1]]
        plain = zlib.decompress(pt)
        m = pb_parse(plain)
        sid = _f_bytes(m, 1)
        server_pub = _f_bytes(m, 2)
        if not sid or not server_pub:
            raise Exception("invalid handshake response")
        self.session_id = sid.decode("utf-8")
        sx = int.from_bytes(server_pub[1:33], "big")
        sy = int.from_bytes(server_pub[33:65], "big")
        shared = ecdh_shared(priv_d, sx, sy)
        inner = hmac_mod.new(self.session_id.encode("utf-8"), shared, hashlib.sha256).digest()
        self.session_key = hmac_mod.new(inner, b"v2-session\x01", hashlib.sha256).digest()
        return True

    # ---- 加解密 ----
    def _encrypt(self, data):
        nonce = bytes(random.getrandbits(8) for _ in range(12))
        comp = zlib.compressobj(6, zlib.DEFLATED, -15)
        raw = comp.compress(data) + comp.flush()
        return nonce + aes_gcm_encrypt(self.session_key, nonce, raw)

    def _decrypt(self, data):
        if len(data) < 28:
            raise Exception("invalid GCM payload")
        pt = aes_gcm_decrypt(self.session_key, data[:12], data[12:])
        d = zlib.decompressobj(-15)
        return d.decompress(pt) + d.flush()

    # ---- 业务请求 ----
    def request(self, code, body, i2=3):
        if not self.session_id:
            self.handshake()
        if code == 61 and self.last_m61 > 0:
            wait = 2.8 - (time.time() - self.last_m61)
            if wait > 0:
                time.sleep(wait)
        if code == 61:
            self.last_m61 = time.time()
        rid = int(time.time() * 1000)
        if rid <= self.last_rid:
            rid = self.last_rid + 1
        self.last_rid = rid
        inner = (pb_varint(1, rid) + pb_varint(2, i2) + pb_varint(3, code)
                 + pb_bytes(4, self.device_id) + pb_bytes(5, b"")
                 + pb_bytes(6, body) + pb_varint(7, rid))
        outer = pb_varint(1, rid) + pb_bytes(2, self._encrypt(inner))
        resp = self._raw_post(outer, {"X-Session-Id": self.session_id})
        outer_map = pb_parse(resp)
        f2 = _f_bytes(outer_map, 2)
        if f2 is not None and len(f2) >= 28:
            inner_map = pb_parse(self._decrypt(f2))
            st = _f_int(inner_map, 2, -1)
            if _f_bytes(inner_map, 4) is None and st > 0:
                err = _f_str(inner_map, 3)
                raise Exception("服务端错误 code=%d: %s" % (st, err or ("code=" + str(st))))
            return inner_map
        err = _f_str(outer_map, 3)
        raise Exception("服务端拒绝请求: %s" % (err or "服务端拒绝请求"))

    def payload_of(self, code, body, i2=3):
        try:
            resp = self.request(code, body, i2)
            f4 = _f_bytes(resp, 4)
            return f4 if f4 is not None else b""
        except Exception as e:
            self.last_error = str(e)
            return b""

    # ---- boot ----
    def do_boot(self):
        app_info = (pb_bytes(1, APP_NAME) + pb_bytes(2, self.app_version)
                    + pb_bytes(3, PKG) + pb_bytes(4, self.device_id)
                    + pb_bytes(5, self.version_code))
        dev_info = (pb_bytes(1, self.device_id) + pb_varint(2, 0) + pb_bytes(3, "11")
                    + pb_bytes(4, "Pixel 4")
                    + pb_bytes(5, "google/redfin/redfin:11/RQ3A.211001.001")
                    + pb_bytes(6, "google") + pb_bytes(7, "redfin") + pb_varint(8, 0)
                    + pb_bytes(9, "unknown") + pb_bytes(10, "unknown")
                    + pb_varint(11, 0) + pb_varint(12, 30))
        body = (pb_bytes(1, "v1") + pb_bytes(2, "Android 11") + pb_bytes(3, "gulu")
                + pb_bytes(4, app_info) + pb_bytes(5, dev_info))
        resp = self.request(0, body, i2=1)
        f4 = _f_bytes(resp, 4)
        if f4:
            m4 = pb_parse(f4)
            for item in m4.get(7, []):
                if isinstance(item, bytes):
                    im = pb_parse(item)
                    name = _f_str(im, 2)
                    url = _f_str(im, 3)
                    pid = _f_int(im, 1, 0)
                    if name and url:
                        self.parse_apis[name] = url
                        if pid:
                            self.parse_api_ids[name] = pid

    def ensure_ready(self):
        if self.booted:
            return
        last_err = ""
        for ver, code in APP_VERSIONS:
            self.app_version, self.version_code = ver, code
            self.session_id = ""
            self.session_key = b""
            self.last_rid = 0
            try:
                self.do_boot()
                f4 = self.payload_of(66, pb_varint(1, 48) + pb_varint(2, 1), 3)
                if f4 and len(f4) > 100:
                    self.booted = True
                    return
            except Exception as e:
                last_err = str(e)
        self.last_error = last_err
        raise Exception("咕噜服务不可用: %s" % (last_err or "boot 失败"))

    # ---- 列表解析 ----
    def item_to_home(self, m):
        vid = _f_int(m, 1, 0)
        name = _f_str(m, 3)
        if not vid or not name:
            return None
        d = {"vod_id": str(vid), "vod_name": name}
        pic = _f_str(m, 6)
        if pic:
            d["vod_pic"] = pic
        remark = _f_str(m, 11) or _f_str(m, 9)
        if remark:
            d["vod_remark"] = remark
        return d

    def vod_list_from_payload(self, payload):
        result = []
        if not payload:
            return result
        outer = pb_parse(payload)
        for _field, vals in outer.items():
            for v in vals:
                if isinstance(v, bytes) and len(v) >= 30:
                    try:
                        m = pb_parse(v)
                    except Exception:
                        continue
                    f66 = _f_list_bytes(m, 66)
                    if f66:
                        for b in f66:
                            try:
                                obj = self.item_to_home(pb_parse(b))
                            except Exception:
                                obj = None
                            if obj:
                                result.append(obj)
                    else:
                        has_long2 = any(isinstance(x, int) for x in m.get(2, []))
                        if has_long2:
                            try:
                                obj = self.item_to_home(m)
                            except Exception:
                                obj = None
                            if obj:
                                result.append(obj)
                        else:
                            for b in _f_list_bytes(m, 3):
                                if len(b) > 30:
                                    try:
                                        obj = self.item_to_home(pb_parse(b))
                                    except Exception:
                                        obj = None
                                    if obj:
                                        result.append(obj)
        return result

    def meta_of(self, payload, field_no):
        out = {}
        if not payload:
            return out
        try:
            outer = pb_parse(payload)
            first = _f_bytes(outer, field_no)
            if not first:
                return out
            inner = pb_parse(first)
            for k, vals in inner.items():
                for v in vals:
                    if isinstance(v, int):
                        out[k] = v
        except Exception:
            pass
        return out

    # ---- 分类/feed ----
    def resolve_feed(self, tid, filters):
        tid = (tid or "").strip()
        conf = CHANNEL_CONF.get(tid)
        if conf is None:
            mapped = LEGACY_MAP.get(tid)
            if mapped is not None:
                conf = CHANNEL_CONF.get(mapped)
            if conf is None:
                try:
                    return int(tid)
                except Exception:
                    return 0
        feed = conf[0]
        if filters:
            by = filters.get("by") or filters.get("sort")
            if by:
                by = str(by).strip()
                for pair in conf[1]:
                    if pair[0] == by:
                        feed = pair[0]
                        break
        try:
            return int(feed)
        except Exception:
            return 0

    def build_filters(self):
        out = {}
        for tid, _name in CATEGORIES:
            conf = CHANNEL_CONF.get(tid)
            if conf and conf[1]:
                # "全部" 用空值 (TVBox 约定), 其余选项沿用 feed 值; 避免重复的"全部"
                opts = [{"n": "全部", "v": ""}]
                for pair in conf[1]:
                    if pair[1] == "全部":
                        continue
                    opts.append({"n": pair[1], "v": pair[0]})
                out[tid] = [{"key": "by", "name": "榜单", "value": opts}]
        return out

    # ---- 播放解析 ----
    def _cipher_prefix(self, url):
        if not url:
            return None
        for k in CIPHER_API.keys():
            if url.startswith(k):
                return k
        return None

    def _parse_api_template(self, name):
        if name in self.parse_apis:
            return self.parse_apis[name]
        return API_FALLBACK.get(name)

    def parse_by_template(self, template, url):
        if not template or not url:
            return ""
        full = template + urllib.parse.quote(url, safe="")
        status, body = _http_get(full, timeout=20)
        if status < 200 or status >= 300 or not body:
            return ""
        text = body.decode("utf-8", "replace")
        try:
            j = json.loads(text)
            u = j.get("url", "") if isinstance(j, dict) else ""
            if u:
                return u.strip()
        except Exception:
            pass
        # 兜底: 从 "url":"..." 里抠
        m = re.search(r'"url"\s*:\s*"([^"]+)"', text)
        if m:
            return m.group(1).replace("\\/", "/")
        # 再兜底: 第一个 http(s) 链接
        m = re.search(r'(https?://[^\s"\'<>]+)', text)
        if m:
            return m.group(1).replace("\\/", "/")
        return ""

    def server_parse(self, url):
        for name in ("咖啡4K", "咖啡"):
            pid = self.parse_api_ids.get(name)
            if pid is None:
                pid = 23 if name == "咖啡4K" else 22
            try:
                body = pb_varint(1, pid) + pb_bytes(2, url)
                payload = self.payload_of(69, body, 3)
                if payload:
                    m = pb_parse(payload)
                    u = _f_str(m, 2)
                    if u.startswith("http"):
                        return u
            except Exception:
                continue
        return ""

    def resolve_play_url(self, flag, url):
        # 1) 目标线路的解析接口
        tried = []
        name = FLAG_API.get(flag or "")
        if not name and url:
            prefix = self._cipher_prefix(url)
            if prefix:
                name = CIPHER_API.get(prefix)
        candidates = []
        if name:
            candidates.append(name)
        for n in PARSE_TRY_ORDER:
            if n not in candidates:
                candidates.append(n)
        for n in candidates:
            tmpl = self._parse_api_template(n)
            if not tmpl or tmpl in tried:
                continue
            tried.append(tmpl)
            for _ in range(2):
                try:
                    u = self.parse_by_template(tmpl, url)
                except Exception:
                    u = ""
                if u:
                    return u
                time.sleep(0.6)
        # 2) 服务端解析
        try:
            u = self.server_parse(url)
            if u:
                return u
        except Exception:
            pass
        return ""

# ================= TVBox Spider =================
_client = None

def _get_client():
    global _client
    if _client is None:
        _client = GuluClient()
    return _client

class Spider(BaseSpider):
    def getName(self):
        return "咕噜咕噜"

    def getDependence(self):
        return []

    def setExtendInfo(self, extend):
        pass

    def init(self, extend=""):
        pass

    def homeContent(self, filter):
        c = _get_client()
        try:
            c.ensure_ready()
        except Exception as e:
            return {"class": [], "list": []}
        classes = [{"type_id": tid, "type_name": name} for tid, name in CATEGORIES]
        out = {"class": classes}
        if filter:
            try:
                out["filters"] = c.build_filters()
            except Exception:
                pass
        try:
            payload = c.payload_of(66, pb_varint(1, 48) + pb_varint(2, 1), 3)
            out["list"] = c.vod_list_from_payload(payload)[:24]
        except Exception:
            out["list"] = []
        return out

    def homeVideoContent(self):
        c = _get_client()
        try:
            c.ensure_ready()
            payload = c.payload_of(66, pb_varint(1, 48) + pb_varint(2, 1), 3)
            lst = c.vod_list_from_payload(payload)[:24]
        except Exception:
            lst = []
        return {"list": lst}

    def categoryContent(self, tid, pg, filter, extend):
        c = _get_client()
        try:
            pg = int(pg) if pg else 1
        except Exception:
            pg = 1
        out = {"list": [], "page": pg, "pagecount": pg, "limit": 0, "total": 0, "hasmore": 0}
        try:
            c.ensure_ready()
            feed = c.resolve_feed(tid, extend or {})
            if feed <= 0:
                return out
            payload = b""
            for attempt in range(2):
                payload = c.payload_of(66, pb_varint(1, feed) + pb_varint(2, pg), 3)
                if payload and len(payload) > 100:
                    break
                if attempt == 0:
                    time.sleep(1.5)
            lst = c.vod_list_from_payload(payload)
            out["list"] = lst
            meta = c.meta_of(payload, 65)
            total_page = meta.get(3, 0)
            limit = meta.get(2, 0)
            total = meta.get(4, 0)
            if total_page > 0:
                out["pagecount"] = int(total_page)
                out["hasmore"] = 1 if pg < total_page else 0
            else:
                out["pagecount"] = pg + 1 if len(lst) >= 2 else pg
                out["hasmore"] = 1 if len(lst) >= 2 else 0
            out["limit"] = int(limit) if limit > 0 else len(lst)
            out["total"] = int(total) if total > 0 else len(lst)
        except Exception:
            pass
        return out

    def detailContent(self, ids):
        c = _get_client()
        out = {"list": []}
        try:
            c.ensure_ready()
            vid = 0
            if ids:
                try:
                    vid = int(str(ids[0]).strip())
                except Exception:
                    vid = 0
            if vid <= 0:
                return out
            body = pb_varint(1, vid) + pb_bytes(4, "APP_PLATFORM_ANDROID_TV") + pb_varint(5, 0)
            payload = c.payload_of(62, body, 3)
            if not payload:
                return out
            m = pb_parse(payload)
            vod = {"vod_id": str(vid)}
            name = _f_str(m, 5)
            if name:
                vod["vod_name"] = name
            pic = _f_str(m, 13)
            if pic:
                vod["vod_pic"] = pic
            content = _f_str(m, 21)
            if content:
                vod["vod_content"] = content
            remarks = _f_str(m, 22)
            if remarks:
                vod["vod_remarks"] = remarks
            area = _f_str(m, 28)
            if area:
                vod["vod_area"] = area
            year = _f_str(m, 30)
            if year:
                vod["vod_year"] = year
            actors = [_f_str(m, 17)] if False else None
            actor_list = []
            for v in m.get(17, []):
                if isinstance(v, bytes):
                    try:
                        actor_list.append(v.decode("utf-8"))
                    except Exception:
                        pass
            actor_list = [a for a in actor_list if a and a != "不详"][:12]
            if actor_list:
                vod["vod_actor"] = "、".join(actor_list)
            dir_list = []
            for v in m.get(18, []):
                if isinstance(v, bytes):
                    try:
                        dir_list.append(v.decode("utf-8"))
                    except Exception:
                        pass
            dir_list = [a for a in dir_list if a and a != "不详"]
            if dir_list:
                vod["vod_director"] = "、".join(dir_list)
            type_list = []
            for v in m.get(12, []):
                if isinstance(v, bytes):
                    try:
                        type_list.append(v.decode("utf-8"))
                    except Exception:
                        pass
            type_list = [a for a in type_list if a][:4]
            if type_list:
                vod["type_name"] = "/".join(type_list)
            # 播放组
            play_from = []
            play_url = []
            for grp in m.get(75, []):
                if not isinstance(grp, bytes):
                    continue
                try:
                    gm = pb_parse(grp)
                except Exception:
                    continue
                gname = _f_str(gm, 1)
                if not gname:
                    continue
                display = LINE_NAMES.get(gname, gname)
                eps = []
                for ep in gm.get(2, []):
                    if not isinstance(ep, bytes) or len(ep) <= 10:
                        continue
                    try:
                        em = pb_parse(ep)
                    except Exception:
                        continue
                    url = _f_str(em, 3)
                    if not url:
                        continue
                    ename = _f_str(em, 4)
                    if not ename:
                        eid = _f_int(em, 1, 0)
                        ename = ("第%d集" % eid) if eid > 0 else ""
                    if not ename:
                        continue
                    eps.append((ename, url))
                if not eps:
                    continue
                # 同名组去重
                disp = display
                n = 2
                while disp in play_from:
                    disp = "%s%d" % (display, n)
                    n += 1
                play_from.append(disp)
                play_url.append("#".join("%s$%s" % (nm, u) for nm, u in eps))
            if play_from:
                vod["vod_play_from"] = "$$$".join(play_from)
                vod["vod_play_url"] = "$$$".join(play_url)
            out["list"] = [vod]
        except Exception:
            pass
        return out

    def searchContent(self, key, quick, pg="1"):
        c = _get_client()
        try:
            pg = int(pg) if pg else 1
        except Exception:
            pg = 1
        out = {"list": [], "page": pg, "pagecount": pg, "limit": 0, "total": 0, "hasmore": 0}
        key = (key or "").strip()
        if not key:
            return out
        try:
            c.ensure_ready()
            body = pb_bytes(1, key) + pb_varint(2, pg) + pb_bytes(5, pb_varint(1, 1))
            payload = c.payload_of(61, body, 3)
            if payload and len(payload) < 200:
                time.sleep(5.5)
                payload = c.payload_of(61, body, 3)
            lst = c.vod_list_from_payload(payload)
            out["list"] = lst
            meta = c.meta_of(payload, 2)
            total_page = meta.get(3, 0)
            limit = meta.get(2, 0)
            total = meta.get(4, 0)
            if total_page > 0:
                out["pagecount"] = int(total_page)
                out["hasmore"] = 1 if pg < total_page else 0
            else:
                out["pagecount"] = pg + 1 if len(lst) >= 20 else pg
                out["hasmore"] = 1 if len(lst) >= 20 else 0
            out["limit"] = int(limit) if limit > 0 else len(lst)
            out["total"] = int(total) if total > 0 else len(lst)
        except Exception:
            pass
        return out

    def playerContent(self, flag, id, vipFlags):
        c = _get_client()
        url = (id or "").strip()
        if not url:
            return {"parse": 0, "url": "", "header": {"User-Agent": UA}}
        if url.startswith("http"):
            if ".m3u8" in url or "m.php" in url:
                return {"parse": 0, "url": url, "header": {"User-Agent": UA}}
            # http 页面地址: 先走解析接口换直链
            try:
                c.ensure_ready()
                u = c.resolve_play_url(flag, url)
                if u:
                    parse = 0 if (".m3u8" in u or "m.php" in u) else 1
                    return {"parse": parse, "url": u, "header": {"User-Agent": UA}}
            except Exception:
                pass
            return {"parse": 1, "url": url, "header": {"User-Agent": UA}}
        # 密文地址: 解析接口换直链
        try:
            c.ensure_ready()
            u = c.resolve_play_url(flag, url)
            if u:
                parse = 0 if (".m3u8" in u or "m.php" in u) else 1
                return {"parse": parse, "url": u, "header": {"User-Agent": UA}}
        except Exception:
            pass
        return {"parse": 1, "url": url, "header": {"User-Agent": UA}}

    def isVideoFormat(self, url):
        return False

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return [200, "video/mp2t", b"", {}]

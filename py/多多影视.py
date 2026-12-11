#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 多多影视（dduotv01.top）TVBox/FongMi Python 源
# 站点形态：Vue SPA + 自研 JSON 接口（/api.php/web/*），详情给的是 MacCMS 形态的
# 线路/集数串，但每集 URL 不是直链、是各线路的加密令牌，必须走站点的
# /api.php/web/decode/url（protobuf+签名）换直链。签名协议从站点自己的
# web_app_wasm 中逆向并纯 Python 复现（见 _dd_ 子系统），与 WASM 版逐字节一致。

import hashlib
import json
import os
import re
import sys
import time

sys.path.append('..')
try:
    from base.spider import Spider
except ImportError:
    class Spider(object):
        def init(self, extend=""):
            pass

try:
    import requests
    from requests.adapters import HTTPAdapter
    try:
        from urllib3.util.retry import Retry
    except Exception:
        Retry = None
except ImportError:
    requests = None
    HTTPAdapter = None
    Retry = None

import urllib.request
import urllib.error
import urllib.parse

MOBILE_UA = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
             "(KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36")
PC_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
         "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

SITE = {
    'id': 'dduo',
    'name': '多多影视',
    # dduotv01.top 是用户给的主域名；duoduozhuiju.com 是站点 home 接口
    # siteConfig.domain 自报的官方域名，作探活兜底。
    'site': ['https://dduotv01.top', 'https://duoduozhuiju.com'],
}

# 接口固定头：X-Client 与 web-sign 都写死在站点前端 JS 里，缺了接口直接拒。
API_HEADERS = {
    'X-Client': '8f3d2a1c7b6e5d4c9a0b1f2e3d4c5b6a',
    'web-sign': 'ddtvf65f3a83d6d9ad6f',
    'Accept': 'application/json',
    'User-Agent': MOBILE_UA,
}

# 分类与筛选词表：逐字抄自站点 TypePage 的前端筛选表（2026-12-09 实测），
# 不是 MacCMS 常规词表——本站 vod_class 存的是「动作片/国产动漫」这类值，
# 但筛选参数只认前端表里的短词，传错词服务端静默给未筛选结果。
_YEAR_NOW = time.localtime().tm_year


def _years(floor, extras):
    ys = [str(y) for y in range(_YEAR_NOW, floor - 1, -1)]
    return ys + list(extras)


FILTERS = {
    '电影': {
        'class': ["动作", "喜剧", "爱情", "科幻", "恐怖", "悬疑", "犯罪", "战争",
                  "动画", "冒险", "历史", "灾难", "纪录", "剧情"],
        'area': ["大陆", "香港", "台湾", "美国", "日本", "韩国", "泰国", "印度",
                 "英国", "法国", "德国", "加拿大", "西班牙", "意大利", "澳大利亚"],
        'year': _years(2016, ["2015-2011", "2010-2000", "90年代", "80年代", "更早"]),
    },
    '剧集': {
        'class': ["爱情", "古装", "武侠", "历史", "家庭", "喜剧", "悬疑", "犯罪",
                  "战争", "奇幻", "科幻", "恐怖"],
        'area': ["大陆", "香港", "台湾", "美国", "日本", "韩国", "泰国", "英国"],
        'year': _years(2021, ["2020-2016", "2015-2011", "2010-2000", "更早"]),
    },
    '综艺': {
        'class': ["真人秀", "音乐", "脱口秀", "歌舞", "爱情"],
        'area': ["大陆", "香港", "台湾", "美国", "日本", "韩国"],
        'year': _years(2011, ["更早"]),
    },
    '动漫': {
        'class': ["冒险", "奇幻", "科幻", "武侠", "悬疑"],
        'area': ["大陆", "日本", "欧美"],
        'year': _years(2011, ["更早"]),
    },
}
SORTS = [("hits", "热门"), ("time", "最新"), ("score", "高分")]
CLASSES = ["电影", "剧集", "动漫", "综艺"]

_TAG_RE = re.compile(r'<[^>]+>')
_WS_RE = re.compile(r'\s+')


def _strip_html(text):
    if not text:
        return ""
    t = _TAG_RE.sub(' ', str(text))
    return _WS_RE.sub(' ', t).strip()


# ============================================================
# _dd_ 子系统：decode/url 的 protobuf+签名协议（纯 Python 复现）
#
# 为什么不用站点 WASM：壳里没有 WASM 运行时，只能把算法搬出来。
# 协议从站点 web_app_wasm_bg.wasm 静态逆向 + 黑盒对拍确认：
# - 请求体是 protobuf：{1:令牌, 2:线路code, 3:毫秒时间戳, 4:nonce,
#   5:sign, 6:aid, 7:1}；响应 {1:code, 2:msg, 3:data(直链)}。
# - sign = SHA256("finger={F}&id={AID}&nonce={N}&sk={SK}&time={T}&v=1")
#   的大写 hex；nonce 是 16 字节随机的 hex 小写串。
# - FINGER/SK/AID 三个常量在 WASM 里以 16 字节循环 XOR 加密存放
#   （密钥 3a7c1e5f8b2d4e9ac36f1182d457a90c），解出即下面三个值；
#   它们是站点 Web 客户端自己的指纹/密钥，全站访客共用同一组，
#   性质与 App 内置的客户端密钥相同，不是任何用户的凭据。
# ============================================================
_DD_FINGER = 'WF-2c064bc5b3400788f31b848849bc3a60f835423ba2dfe69d7ea93974c216e4f2'
_DD_SK = 'WEB-50a8e9c84a1dc05669a692ded99a2dac46527229e607a7be15db88dbc59059d1'
_DD_AID = 'com.web.player'

# decode 失败 msg 的定性映射：这三个是服务端原样回的错误码字符串，
# 与站点前端的提示文案一一对应，属线路级门控、不是游客身份问题
# （全站游客共用同一签名身份，不存在「登录后解锁」的游客路径）。
_DD_ERR_MSG = {
    'PLATFORM_NOT_ALLOWED': '高清线路，请在 APP 中观看（网页端限制）',
    'LOGIN_REQUIRED': '该线路需登录后观看',
    'VIP_REQUIRED': '该线路为 VIP 专享线路',
}


def _dd_varint(n):
    out = bytearray()
    while True:
        b = n & 0x7f
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            break
    return bytes(out)


def _dd_field_str(num, s):
    b = s.encode('utf-8') if isinstance(s, str) else s
    return bytes([(num << 3) | 2]) + _dd_varint(len(b)) + b


def _dd_field_var(num, v):
    return bytes([(num << 3) | 0]) + _dd_varint(v)


def _dd_parse_pb(raw):
    i, fields = 0, {}
    while i < len(raw):
        tag = raw[i]
        i += 1
        fn, wt = tag >> 3, tag & 7
        if wt == 2:
            ln, sh = 0, 0
            while True:
                b = raw[i]
                i += 1
                ln |= (b & 0x7f) << sh
                sh += 7
                if not b & 0x80:
                    break
            fields[fn] = raw[i:i + ln]
            i += ln
        elif wt == 0:
            v, sh = 0, 0
            while True:
                b = raw[i]
                i += 1
                v |= (b & 0x7f) << sh
                sh += 7
                if not b & 0x80:
                    break
            fields[fn] = v
        else:
            raise ValueError('bad wire type')
    return fields


def _dd_build_request(token, frm, now_ms, nonce):
    msg = 'finger=%s&id=%s&nonce=%s&sk=%s&time=%s&v=1' % (
        _DD_FINGER, _DD_AID, nonce, _DD_SK, now_ms)
    sign = hashlib.sha256(msg.encode('utf-8')).hexdigest().upper()
    return (_dd_field_str(1, token) + _dd_field_str(2, frm) +
            _dd_field_var(3, now_ms) + _dd_field_str(4, nonce) +
            _dd_field_str(5, sign) + _dd_field_str(6, _DD_AID) +
            _dd_field_var(7, 1))


def make_session():
    if requests is None:
        return None
    try:
        s = requests.Session()
        if Retry is not None and HTTPAdapter is not None:
            retry = Retry(total=1, backoff_factor=0.2,
                          status_forcelist=[429, 500, 502, 503, 504])
            adapter = HTTPAdapter(max_retries=retry, pool_connections=8,
                                  pool_maxsize=32)
            s.mount('http://', adapter)
            s.mount('https://', adapter)
        return s
    except Exception:
        return None


class Spider(Spider):
    def __init__(self):
        self.session = None
        self.host = None
        self._dead_until = 0
        self._api_cache = {}
        self._play_cache = {}

    # ---------- 基础 ----------

    def init(self, extend=""):
        self.session = make_session()
        self.host = None
        self._dead_until = 0
        self._api_cache = {}
        self._play_cache = {}

    def getName(self):
        return SITE['name']

    def _ensure_host(self):
        if self.host:
            return self.host
        now = time.time()
        if now < self._dead_until:
            return None
        for base in SITE['site']:
            try:
                data = self._http_get(base + '/api.php/web/index/home',
                                      timeout=8, raw_host=True)
                if data and data.get('code') == 200:
                    self.host = base
                    return base
            except Exception:
                pass
        self._dead_until = now + 300
        return None

    def _http_get(self, url, params=None, timeout=15, raw_host=False):
        """GET JSON。raw_host=True 时 url 已含域名（探活用）。"""
        if params:
            sep = '&' if '?' in url else '?'
            url = url + sep + urllib.parse.urlencode(params)
        if self.session is not None:
            r = self.session.get(url, headers=API_HEADERS, timeout=timeout)
            r.encoding = 'utf-8'
            return r.json()
        req = urllib.request.Request(url, headers=API_HEADERS)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode('utf-8', 'replace'))

    def _api_get(self, path, params=None, ttl_ok=600, ttl_fail=45):
        """带内存缓存的接口 GET：成功长 TTL、失败短 TTL，避免坏接口被反复打。"""
        host = self._ensure_host()
        if not host:
            return None
        key = path + '|' + json.dumps(params or {}, sort_keys=True,
                                      ensure_ascii=False)
        now = time.time()
        hit = self._api_cache.get(key)
        if hit and hit[0] > now:
            return hit[1]
        try:
            data = self._http_get(host + path, params=params)
            if data and data.get('code') == 200:
                self._api_cache[key] = (now + ttl_ok, data)
                return data
            self._api_cache[key] = (now + ttl_fail, None)
            return None
        except Exception:
            self._api_cache[key] = (now + ttl_fail, None)
            return None

    def _vod_item(self, it):
        return {
            'vod_id': str(it.get('vod_id', '')),
            'vod_name': it.get('vod_name', '') or '',
            'vod_pic': it.get('vod_pic', '') or '',
            'vod_remarks': it.get('vod_remarks', '') or '',
        }

    # ---------- 接口 ----------

    def homeContent(self, filter=False):
        classes = [{'type_id': name, 'type_name': name} for name in CLASSES]
        filters = {}
        if filter:
            for name in CLASSES:
                f = FILTERS[name]
                filters[name] = {
                    'class': [{'n': '全部', 'v': ''}] +
                             [{'n': c, 'v': c} for c in f['class']],
                    'area': [{'n': '全部', 'v': ''}] +
                            [{'n': a, 'v': a} for a in f['area']],
                    'year': [{'n': '全部', 'v': ''}] +
                            [{'n': y, 'v': y} for y in f['year']],
                    'by': [{'n': n, 'v': v} for v, n in SORTS],
                }
        return {'class': classes, 'filters': filters}

    def homeVideoContent(self):
        data = self._api_get('/api.php/web/index/home')
        vods = []
        if data:
            d = data.get('data') or {}
            items = d.get('recommend') or []
            if not items:
                for cat in d.get('categories') or []:
                    items.extend(cat.get('videos') or [])
            seen = set()
            for it in items:
                vid = str(it.get('vod_id', ''))
                if vid and vid not in seen:
                    seen.add(vid)
                    vods.append(self._vod_item(it))
        return {'list': vods}

    def categoryContent(self, tid, pg, filter, extend):
        extend = extend or {}
        params = {'type_name': tid, 'page': int(pg or 1),
                  'sort': extend.get('by') or 'hits'}
        for k in ('class', 'area', 'year'):
            v = extend.get(k)
            if v:
                params[k] = v
        data = self._api_get('/api.php/web/filter/vod', params=params)
        vods = []
        if data:
            for it in data.get('data') or []:
                vods.append(self._vod_item(it))
        # 服务端 total/pageCount 是写死的假值（恒 24/1），真实翻页靠
        # 「空页即止」：页不满 24 条按最后一页报，满页就给大页数让壳继续翻。
        pagecount = 999 if len(vods) >= 24 else int(pg or 1)
        return {'list': vods, 'page': int(pg or 1), 'pagecount': pagecount,
                'limit': 24, 'total': 999999}

    def searchContent(self, key, quick, pg="1"):
        data = self._api_get('/api.php/web/search/index',
                             params={'wd': key, 'page': int(pg or 1),
                                     'limit': 30})
        vods = []
        if data:
            for it in data.get('data') or []:
                vods.append(self._vod_item(it))
        return {'list': vods, 'page': int(pg or 1)}

    def detailContent(self, ids):
        vod_id = str(ids[0]) if ids else ''
        data = self._api_get('/api.php/web/vod/get_detail',
                             params={'vod_id': vod_id})
        if not data or not data.get('data'):
            return {'list': []}
        v = data['data'][0]
        # 线路顺序按站点 vodplayer.sort 降序（与网页端一致），
        # 展示名用 show（ZJ4K/NB蓝光…），真实 code 编进集数 id 的 @ 前缀，
        # 因为 playerContent 拿到的 flag 是展示名、靠它反查不可靠。
        players = {}
        for p in data.get('vodplayer') or []:
            try:
                players[p.get('from')] = (
                    p.get('show') or p.get('from'),
                    float(p.get('sort') or 0))
            except Exception:
                pass
        froms = (v.get('vod_play_from') or '').split('$$$')
        url_groups = (v.get('vod_play_url') or '').split('$$$')
        lines = []
        for frm, group in zip(froms, url_groups):
            if not frm:
                continue
            show, sortv = players.get(frm, (frm, 0))
            eps = []
            for ep in group.split('#'):
                if '$' not in ep:
                    continue
                name, token = ep.split('$', 1)
                eps.append('%s$%s@%s' % (name, frm, token))
            if eps:
                lines.append((sortv, show, '#'.join(eps)))
        lines.sort(key=lambda x: -x[0])
        area = v.get('vod_area') or []
        cls = v.get('vod_class') or []
        vod = {
            'vod_id': str(v.get('vod_id', vod_id)),
            'vod_name': v.get('vod_name', '') or '',
            'vod_pic': v.get('vod_pic', '') or '',
            'vod_remarks': v.get('vod_remarks', '') or '',
            'vod_year': str(v.get('vod_year', '') or ''),
            'vod_area': ','.join(area) if isinstance(area, list) else str(area),
            'vod_actor': v.get('vod_actor', '') or '',
            'vod_director': v.get('vod_director', '') or '',
            'type_name': ','.join(cls) if isinstance(cls, list)
                         else str(cls or ''),
            'vod_content': _strip_html(v.get('vod_content')),
            'vod_play_from': '$$$'.join(x[1] for x in lines),
            'vod_play_url': '$$$'.join(x[2] for x in lines),
        }
        return {'list': [vod]}

    def playerContent(self, flag, id, vipFlags):
        try:
            return self._play(flag, id)
        except Exception:
            return {'parse': 0, 'msg': '播放解析异常，请重试或换线路'}

    def _play(self, flag, pid):
        pid = str(pid or '')
        if pid.startswith('http://') or pid.startswith('https://'):
            return {'parse': 0, 'url': pid, 'header': {'User-Agent': PC_UA}}
        if '@' in pid:
            frm, token = pid.split('@', 1)
        else:
            frm, token = '', pid
        if not token:
            return {'parse': 0, 'msg': '集数地址为空，请换线路'}
        now = time.time()
        hit = self._play_cache.get(token)
        if hit and hit[0] > now:
            return hit[1]
        host = self._ensure_host()
        if not host:
            return {'parse': 0, 'msg': '站点暂时不可达，请稍后重试'}
        # decode 服务端偶发「解码失败，返回原始URL」（上游线路抖动，
        # 实测同一令牌重试即成功），故失败重试两轮；门控类错误不重试。
        last_msg = '解码失败，请重试或换线路'
        for attempt in range(3):
            try:
                code, msg, url = self._dd_decode(host, token, frm)
            except Exception:
                code, msg, url = 0, '', ''
            if code == 1 and url.startswith('http'):
                result = {'parse': 0, 'url': url,
                          'header': {'User-Agent': PC_UA}}
                self._play_cache[token] = (now + 300, result)
                return result
            if msg in _DD_ERR_MSG:
                return {'parse': 0, 'msg': _DD_ERR_MSG[msg]}
            if msg and '停用' in msg:
                return {'parse': 0, 'msg': msg}
            if msg:
                last_msg = msg
            time.sleep(0.6)
        result = {'parse': 0, 'msg': last_msg}
        self._play_cache[token] = (now + 30, result)
        return result

    def _dd_decode(self, host, token, frm):
        """POST /api.php/web/decode/url（protobuf），返回 (code, msg, data)。"""
        body = _dd_build_request(token, frm, int(time.time() * 1000),
                                 os.urandom(16).hex())
        url = host + '/api.php/web/decode/url'
        headers = {
            'Content-Type': 'application/x-protobuf',
            'Accept': 'application/x-protobuf',
            'web-sign': API_HEADERS['web-sign'],
            'X-Client': API_HEADERS['X-Client'],
            'User-Agent': MOBILE_UA,
        }
        if self.session is not None:
            r = self.session.post(url, data=body, headers=headers,
                                  timeout=20)
            raw = r.content
        else:
            req = urllib.request.Request(url, data=body, headers=headers,
                                         method='POST')
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read()
        f = _dd_parse_pb(raw)
        code = f.get(1, 0)
        msg = f.get(2, b'')
        data = f.get(3, b'')
        if isinstance(msg, bytes):
            msg = msg.decode('utf-8', 'replace')
        if isinstance(data, bytes):
            data = data.decode('utf-8', 'replace')
        return code, msg, data

    def isVideoFormat(self, url):
        if not url:
            return False
        u = str(url).lower()
        return '.m3u8' in u or '.mp4' in u or '.flv' in u or '.ts' in u

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return []

    def action(self, action, value):
        return ""

    def destroy(self):
        try:
            if self.session is not None:
                self.session.close()
        except Exception:
            pass

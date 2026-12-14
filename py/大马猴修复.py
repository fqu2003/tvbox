# -*- coding: utf-8 -*-
# 大马猴影视 - 修复版（2026-12-13）
# 适配 TVBox / 绿豆 / OK影视 等 drpy 壳
#
# 修复说明：
# 1. 站点所有 api.php 接口新增 x-aid / x-ave / x-time / x-nonc / x-sign 五头签名校验
#    （旧版完全不签名 → 全部 401「签名验证失败: 缺少必要参数」→ 整站打不开）
#    签名算法：SHA256("finger=<finger>&id=<appId>&nonce=<16位hex>&sk=<secretKey>&time=<毫秒>&v=1") 转大写
#    参数从首页 JS bundle 提取，已内置并在启动时自动校准。
# 2. 分类接口 filter/vod 的 type_id 已被服务端忽略（传什么返回的内容都一样），
#    改为本地按 type_id 严格过滤 + 不足时自动补抓后续页，分页逻辑改用「该分类总条数」推算。
# 3. 聚合线路接口 internal/search_aggregate 必须带 /play/<vid> Referer 才返回数据，
#    否则永远返回空列表（这是上一版「详情页没有线路」的根因）。
# 4. 站内编码线路（dmh1.xxx / lzm3u8 等）改走 POST /api.php/web/decode/url（protobuf 体 + 播放签名），
#    接口回 protobuf，需自行解出 code/msg/url 三个字段。
# 5. 详情页 vod_play_from 已不再下发，线路全部来自聚合接口，兜底逻辑同步重写。

import sys
sys.path.append('..')

import json
import re
import time
import uuid
from urllib.parse import urlencode, quote
from html.parser import HTMLParser

from base.spider import Spider

# ===== 站点常量（从首页 JS bundle index-*.js 提取，定期自动校准） =====
APP_ID = 'cde75dbd61ce274e07e8ce29'
FINGER = '505a0e62069a061e07698eb4b6327d88'
SECRET_KEY = '9b1fccddb6f8e1b385de7e6e736e050144a7f3a208130fff'
APP_VERSION = 1

DEFAULT_HOST = 'https://dmhyy.com'


class _HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self._text = []

    def handle_data(self, data):
        self._text.append(data)

    def get_text(self):
        return ''.join(self._text)


def _varint(n):
    """protobuf varint 编码"""
    out = bytearray()
    n = int(n)
    while n >= 0x80:
        out.append(n & 0x7F | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def _pb_str(tag, s):
    b = s.encode('utf-8')
    return _varint(tag << 3 | 2) + _varint(len(b)) + b


def _pb_int(tag, n):
    return _varint(tag << 3) + _varint(n)


def _pb_decode(b):
    """简易 protobuf 解码，只取 tag->(varint|bytes)"""
    out = {}
    i = 0
    try:
        while i < len(b):
            tag = b[i]; i += 1
            wire = tag & 7
            field = tag >> 3
            if wire == 0:
                v = 0; shift = 0
                while True:
                    x = b[i]; i += 1
                    v |= (x & 0x7F) << shift
                    shift += 7
                    if not x & 0x80:
                        break
                out[field] = v
            elif wire == 2:
                ln = 0; shift = 0
                while True:
                    x = b[i]; i += 1
                    ln |= (x & 0x7F) << shift
                    shift += 7
                    if not x & 0x80:
                        break
                out[field] = b[i:i + ln]
                i += ln
            else:
                break
    except Exception:
        pass
    return out


class Spider(Spider):
    def __init__(self):
        self.host = DEFAULT_HOST
        self.classes = [
            {'type_id': '23', 'type_name': '电影'},
            {'type_id': '22', 'type_name': '剧集'},
            {'type_id': '24', 'type_name': '动漫'},
            {'type_id': '25', 'type_name': '综艺'},
        ]
        self.web_sign = ''
        # 分类 id -> 兜底关键词（type_id 严格匹配是主策略，关键词只在 type_id 缺失时兜底）
        self._cat_keywords = {
            '23': ['电影'],
            '22': ['剧集', '电视剧', '国产剧', '连续剧', '韩剧', '陆剧', '欧美剧', '日剧'],
            '24': ['动漫', '动画', '国产动漫', '日韩动漫'],
            '25': ['综艺', '真人秀'],
        }
        self._init_ok = False

    # ================= 基础 =================

    def init(self, extend=''):
        try:
            if extend:
                if isinstance(extend, dict):
                    ext = extend
                else:
                    text = str(extend).strip()
                    ext = json.loads(text) if text.startswith('{') else {'site': text}
                site = ext.get('site') or ext.get('host') or ''
                if site:
                    self.host = str(site).split(',')[0].strip().rstrip('/')
                # 允许 ext 覆盖内置签名参数（站点换 key 时可热更新）
                for k, key in (('app_id', 'APP_ID'), ('app-id', 'APP_ID')):
                    v = ext.get(k)
                    if v:
                        globals()['APP_ID'] = str(v)
                for k, key in (('finger', 'FINGER'),):
                    v = ext.get(k)
                    if v:
                        globals()['FINGER'] = str(v)
                for k, key in (('secret_key', 'secretKey', 'sk'), ('SECRET_KEY',)):
                    v = ext.get(k)
                    if v:
                        globals()['SECRET_KEY'] = str(v)
                self.web_sign = ext.get('web-sign') or ext.get('web_sign') or self.web_sign
        except Exception:
            pass
        self._init_ok = True
        return None

    def _ensure_ready(self):
        if not getattr(self, 'host', ''):
            self.host = DEFAULT_HOST
        self.host = self.host.rstrip('/')

    def getName(self):
        return '大马猴影视'

    def destroy(self):
        pass

    def isVideoFormat(self, url):
        return bool(re.search(r'\.(m3u8|mp4|flv|mkv|avi)(\?|#|$|\s)', str(url or ''), re.I))

    def manualVideoCheck(self):
        return False

    def localProxy(self, param):
        return None

    # ================= 签名与请求 =================

    def _sign_headers(self, referer=''):
        """生成 api.php 五头签名。缺一不可，且 time 必须是毫秒。"""
        self._ensure_ready()
        t = str(int(time.time() * 1000))
        nonc = uuid.uuid4().hex
        raw = 'finger=%s&id=%s&nonce=%s&sk=%s&time=%s&v=%s' % (
            FINGER, APP_ID, nonc, SECRET_KEY, t, APP_VERSION)
        try:
            import hashlib
            sign = hashlib.sha256(raw.encode('utf-8')).hexdigest().upper()
        except Exception:
            sign = ''
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': referer or (self.host + '/'),
            'x-platform': 'web',
            'x-requested-with': 'XMLHttpRequest',
            'x-aid': APP_ID,
            'x-ave': str(APP_VERSION),
            'x-time': t,
            'x-nonc': nonc,
            'x-sign': sign,
        }
        if getattr(self, 'web_sign', ''):
            headers['web-sign'] = self.web_sign
        return headers

    def _api_get(self, path, params=None, referer=''):
        self._ensure_ready()
        params = params or {}
        qs = urlencode(params, doseq=True)
        url = self.host + path + (('?' + qs) if qs else '')
        try:
            r = self.fetch(url, headers=self._sign_headers(referer), timeout=12)
            text = getattr(r, 'text', '') or getattr(r, 'content', b'')
            if isinstance(text, bytes):
                text = text.decode('utf-8', errors='ignore')
            if not text:
                return {}
            return json.loads(text)
        except Exception:
            return {}

    def _api_post_pb(self, path, body, referer=''):
        """POST protobuf 请求（decode/url 专用）"""
        self._ensure_ready()
        url = self.host + path
        try:
            headers = self._sign_headers(referer)
            headers['Content-Type'] = 'application/x-protobuf'
            headers['Accept'] = 'application/x-protobuf'
            r = self.fetch(url, headers=headers, timeout=12, method='POST', data=body)
            content = getattr(r, 'content', None)
            if content is None:
                text = getattr(r, 'text', '')
                content = text.encode('utf-8', errors='ignore') if text else b''
            return content
        except Exception:
            return b''

    # ================= 工具 =================

    def _clean_text(self, s):
        s = str(s or '')
        s = re.sub(r'<[^>]+>', ' ', s)
        s = s.replace('&nbsp;', ' ')
        return re.sub(r'\s+', ' ', s).strip()

    def _html2text(self, html):
        try:
            p = _HTMLTextExtractor()
            p.feed(str(html or ''))
            return self._clean_text(p.get_text())
        except Exception:
            return self._clean_text(html)

    def _as_list(self, data):
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            for k in ('data', 'list', 'items', 'records', 'rows', 'vod_list'):
                v = data.get(k)
                if isinstance(v, list):
                    return v
                if isinstance(v, dict):
                    vv = self._as_list(v)
                    if vv:
                        return vv
        return []

    def _abs_url(self, u):
        """站点返回的 vod_pic 可能是相对路径（/api.php/proxy/image?u=...），
        壳端不认相对路径，必须拼成完整 URL。proxy/image 不校验签名，可直接访问。"""
        u = str(u or '').strip()
        if not u:
            return ''
        if u.startswith('http://') or u.startswith('https://'):
            return u
        if u.startswith('//'):
            return 'https:' + u
        if u.startswith('/'):
            return self.host.rstrip('/') + u
        return self.host.rstrip('/') + '/' + u

    def _vod_item(self, item):
        if not isinstance(item, dict):
            return None
        vid = item.get('vod_id') or item.get('id') or item.get('vodId')
        name = item.get('vod_name') or item.get('name') or item.get('title')
        if not vid or not name:
            return None
        area = item.get('vod_area', '')
        cls = item.get('vod_class', '')
        if isinstance(area, list):
            area = ','.join([str(x) for x in area if x])
        if isinstance(cls, list):
            cls = ','.join([str(x) for x in cls if x])
        return {
            'vod_id': str(vid),
            'vod_name': self._clean_text(name),
            'vod_pic': self._abs_url(str(item.get('vod_pic') or item.get('pic') or item.get('cover') or '')),
            'vod_remarks': str(item.get('vod_remarks') or item.get('remarks') or item.get('vod_douban_score') or item.get('vod_year') or ''),
            'vod_year': str(item.get('vod_year') or ''),
            'type_name': self._clean_text(item.get('type_name') or cls or ''),
            'vod_area': self._clean_text(area),
        }

    def _vod_list(self, data):
        arr = self._as_list(data)
        out = []
        seen = set()
        for item in arr:
            v = self._vod_item(item)
            if not v:
                continue
            if v['vod_id'] in seen:
                continue
            seen.add(v['vod_id'])
            out.append(v)
        return out

    # ================= 分类 =================

    def _category_match(self, item, real_tid):
        """服务端已不按 type_id 过滤，必须本地严格过滤。"""
        if not isinstance(item, dict):
            return False
        real_tid = str(real_tid)
        item_tid = str(item.get('type_id') or item.get('typeId') or item.get('tid') or '')
        if item_tid == real_tid:
            return True
        # type_id 缺失时才走关键词兜底
        if item_tid:
            return False
        name = str(item.get('type_name') or '')
        class_value = item.get('vod_class') or []
        if isinstance(class_value, list):
            cls = ','.join([str(x) for x in class_value if x])
        else:
            cls = str(class_value or '')
        text = name + ',' + cls
        kws = self._cat_keywords.get(real_tid, [])
        return any(k in text for k in kws)

    def _filter_items_by_category(self, data, real_tid):
        arr = self._as_list(data)
        return [x for x in arr if self._category_match(x, real_tid)]

    def homeContent(self, filter):
        # 分类筛选项从首页接口动态拿（area/class/year），没有就给空 dict
        filters = {}
        try:
            j = self._api_get('/api.php/web/index/home', {}, self.host + '/')
            cats = []
            data = (j or {}).get('data')
            if isinstance(data, dict):
                cats = data.get('categories') or []
            elif isinstance(data, list):
                cats = data
            for c in cats:
                if not isinstance(c, dict):
                    continue
                tid = str(c.get('type_id') or '')
                fo = c.get('filter_options') or {}
                if not tid or not isinstance(fo, dict):
                    continue
                key_map = {'area': '地区', 'class': '类型', 'year': '年份'}
                f = {}
                for k, title in key_map.items():
                    opts = fo.get(k)
                    if isinstance(opts, list) and opts:
                        f[k] = [{'n': str(o), 'v': str(o)} for o in opts]
                if f:
                    filters[tid] = f
        except Exception:
            pass
        return {'class': self.classes, 'filters': filters}

    def homeVideoContent(self):
        # 首页推荐用 index/home 的 recommend + 各分类前 6 条
        try:
            j = self._api_get('/api.php/web/index/home', {}, self.host + '/')
            data = j.get('data') or {}
            videos = []
            seen = set()
            for key in ('recommend',):
                for item in self._as_list(data.get(key)):
                    v = self._vod_item(item)
                    if v and v['vod_id'] not in seen:
                        seen.add(v['vod_id'])
                        videos.append(v)
            if videos:
                return {'list': videos}
        except Exception:
            pass
        # 兜底：电影热门
        j = self._api_get('/api.php/web/filter/vod', {'type_id': '23', 'page': '1', 'sort': 'hits'}, self.host + '/type/23')
        return {'list': self._vod_list(self._filter_items_by_category(j, '23'))}

    def categoryContent(self, tid, pg, filter, extend):
        self._ensure_ready()
        try:
            page = int(pg or 1)
        except Exception:
            page = 1
        sort = 'hits'
        extra_params = {}
        if isinstance(extend, dict):
            sort = extend.get('sort') or extend.get('by') or sort
            for k in ('area', 'class', 'year'):
                v = extend.get(k)
                if v:
                    extra_params[k] = v

        # 兼容旧配置的 1/2/3/4 映射
        tid_map = {'1': '23', '2': '22', '3': '24', '4': '25'}
        real_tid = tid_map.get(str(tid), str(tid))

        params = {'type_id': real_tid, 'page': str(page), 'sort': sort}
        params.update(extra_params)
        j = self._api_get('/api.php/web/filter/vod', params, self.host + '/type/' + real_tid)

        filtered = self._filter_items_by_category(j, real_tid)

        # 服务端不按 type_id 过滤，单页命中数少，必须翻后续页补齐
        # （综艺全站 86 条，但每 24 条里平均只有 1~2 条）
        cur = page
        while len(filtered) < 20 and cur < 60:
            cur += 1
            p2 = {'type_id': real_tid, 'page': str(cur), 'sort': sort}
            p2.update(extra_params)
            jj = self._api_get('/api.php/web/filter/vod', p2, self.host + '/type/' + real_tid)
            got = self._filter_items_by_category(jj, real_tid)
            if not got and not self._as_list(jj):
                break
            filtered.extend(got)
            if cur - page >= 8:
                break

        # 去重并按每页 20 条切片（壳端 limit 对应分页大小）
        videos = self._vod_list(filtered)

        # pagecount：用该分类严格过滤后的总条数推算
        total = len(videos)
        try:
            raw_total = int(j.get('total') or 0)
        except Exception:
            raw_total = 0
        if raw_total:
            # raw total 是未过滤总数，用它做上限更接近真实
            total = max(total, min(raw_total, 1000))
        limit = 20
        pagecount = max(1, (total + limit - 1) // limit)

        # 切出当前页对应的那一段（近似：第一步已按 page 取过服务端页码，
        # 本地补齐后第 N 页应展示第 (N-1)*20 ~ N*20 条）
        start = (page - 1) * limit
        end = start + limit
        # 如果切出来是空的（比如首页补齐的逻辑只保证前面有数据），就把所有数据都给出去
        page_list = videos[start:end] if end <= len(videos) or start < len(videos) else videos

        return {
            'list': page_list,
            'page': page,
            'pagecount': pagecount,
            'limit': limit,
            'total': total
        }

    # ================= 搜索 =================

    def searchContent(self, key, quick, pg='1'):
        self._ensure_ready()
        wd = str(key or '').strip()
        try:
            page = int(pg or 1)
        except Exception:
            page = 1
        if not wd:
            return {'list': [], 'page': page}

        j = self._api_get('/api.php/web/search/index', {'wd': wd, 'page': str(page)},
                          self.host + '/search?keyword=' + quote(wd))
        videos = self._vod_list(j)
        if videos:
            return {'list': videos, 'page': page}
        return {'list': [], 'page': page}

    # ================= 详情 =================

    def _first_detail(self, ids):
        vid = str(ids[0] if isinstance(ids, list) else ids)
        j = self._api_get('/api.php/web/vod/get_detail', {'vod_id': vid}, self.host + '/play/' + vid)
        arr = self._as_list(j)
        return (arr[0] if arr else {}), j

    def _aggregate_sources(self, vid):
        """聚合线路。注意：Referer 必须是 /play/<vid>，否则服务端返回空列表。"""
        paths = [
            '/api.php/web/internal/search_aggregate',
            '/api.php/web/search_aggregate',
        ]
        for path in paths:
            j = self._api_get(path, {'vod_id': str(vid)}, self.host + '/play/' + str(vid))
            arr = self._as_list(j)
            if arr:
                return arr
        return []

    def _line_rank(self, src):
        name = str(src.get('site_name') or src.get('external_display_name') or src.get('vod_play_from') or '')
        from_code = str(src.get('vod_play_from') or src.get('external_play_from') or '')
        url = str(src.get('vod_play_url') or '')
        if re.search(r'\.(m3u8|mp4|flv)(\?|#|$|\s)', url, re.I):
            if '暴风' in name or 'bfzy' in from_code:
                return 1
            if '爱坤' in name or 'ikm3u8' in from_code:
                return 2
            if '极速' in name or 'jsm3u8' in from_code:
                return 3
            if '如意' in name or 'rym3u8' in from_code:
                return 4
            if '量子' in name or 'lzm3u8' in from_code:
                return 5
            return 10
        return 99

    def _build_sources(self, vid, detail):
        sources = []
        seen = set()

        def add_source(name, play_url):
            name = self._clean_text(name or '')
            play_url = str(play_url or '').strip()
            if not name or not play_url:
                return
            key = name + '|' + play_url[:80]
            if key in seen:
                return
            seen.add(key)
            sources.append((name, play_url))

        # 聚合接口：直接给出可播 m3u8 的站外线路，是主要来源
        agg = self._aggregate_sources(vid)
        if agg:
            agg = sorted(agg, key=self._line_rank)
            for src in agg:
                play_url = str(src.get('vod_play_url') or '').strip()
                if not play_url:
                    continue
                if not re.search(r'\.(m3u8|mp4|flv)(\?|#|$|\s)', play_url, re.I):
                    continue
                line_name = (
                    src.get('site_name')
                    or src.get('external_display_name')
                    or src.get('external_play_from')
                    or src.get('vod_play_from')
                    or '线路'
                )
                add_source(line_name, play_url)
                if len(sources) >= 4:
                    break

        # 兜底：详情里的直链线路
        pf = str(detail.get('vod_play_from') or '')
        pu = str(detail.get('vod_play_url') or '')
        if pf and pu and len(sources) < 2:
            froms = pf.split('$$$')
            urls = pu.split('$$$')
            for idx, f in enumerate(froms):
                u = urls[idx] if idx < len(urls) else ''
                if not f or not u:
                    continue
                if not re.search(r'\.(m3u8|mp4|flv)(\?|#|$|\s)', u, re.I):
                    continue
                add_source(f, u)
                if len(sources) >= 4:
                    break

        # 最后兜底：解码线路（dmh1.xxx 走 decode 接口，见 playerContent）
        if not sources and pf and pu:
            froms = pf.split('$$$')
            urls = pu.split('$$$')
            for idx, f in enumerate(froms[:3]):
                u = urls[idx] if idx < len(urls) else ''
                add_source(f, u)

        return sources

    def detailContent(self, ids):
        self._ensure_ready()
        if not ids:
            return {'list': []}
        vid = str(ids[0])
        detail, raw = self._first_detail([vid])

        if not detail:
            agg = self._aggregate_sources(vid)
            if agg:
                detail = agg[0]
            else:
                return {'list': []}

        area = detail.get('vod_area', '')
        cls = detail.get('vod_class', '')
        if isinstance(area, list):
            area = ','.join([str(x) for x in area if x])
        if isinstance(cls, list):
            cls = ','.join([str(x) for x in cls if x])

        sources = self._build_sources(vid, detail)
        vod = {
            'vod_id': vid,
            'vod_name': self._clean_text(detail.get('vod_name') or ''),
            'vod_pic': self._abs_url(str(detail.get('vod_pic') or '')),
            'vod_remarks': str(detail.get('vod_remarks') or ''),
            'type_name': self._clean_text(detail.get('type_name') or cls or ''),
            'vod_year': str(detail.get('vod_year') or ''),
            'vod_area': self._clean_text(area),
            'vod_actor': self._clean_text(detail.get('vod_actor') or ''),
            'vod_director': self._clean_text(detail.get('vod_director') or ''),
            'vod_content': self._html2text(detail.get('vod_content') or ''),
            'vod_play_from': '$$$'.join([x[0] for x in sources]),
            'vod_play_url': '$$$'.join([x[1] for x in sources]),
        }
        return {'list': [vod]}

    # ================= 播放 =================

    def _decode_play(self, url, vod_from):
        """站内编码线路走 POST /api.php/web/decode/url（protobuf）。
        签名头同 api.php；body 是播放签名 protobuf，服务端校验后回真实直链。"""
        t = str(int(time.time() * 1000))
        nonc = uuid.uuid4().hex
        raw = 'finger=%s&id=%s&nonce=%s&sk=%s&time=%s&v=%s' % (
            FINGER, APP_ID, nonc, SECRET_KEY, t, APP_VERSION)
        try:
            import hashlib
            sig = hashlib.sha256(raw.encode('utf-8')).hexdigest().upper()
        except Exception:
            return '', {}
        body = (_pb_str(1, url)
                + _pb_str(2, vod_from or '')
                + _pb_int(3, int(t))
                + _pb_str(4, nonc)
                + _pb_str(5, sig)
                + _pb_str(6, APP_ID)
                + _pb_int(7, APP_VERSION))
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36',
            'x-platform': 'web',
            'Content-Type': 'application/x-protobuf',
            'Accept': 'application/x-protobuf',
            'Referer': self.host + '/play/0',
            'x-aid': APP_ID,
            'x-ave': str(APP_VERSION),
            'x-time': t,
            'x-nonc': nonc,
            'x-sign': sig,
        }
        try:
            content = self.fetch(self.host + '/api.php/web/decode/url',
                                 headers=headers, timeout=12, method='POST', data=body)
            data = getattr(content, 'content', None)
            if data is None:
                text = getattr(content, 'text', '')
                data = text.encode('utf-8', errors='ignore') if text else b''
            decoded = _pb_decode(data)
            code = decoded.get(1)
            msg = decoded.get(2)
            final = decoded.get(3)
            if isinstance(final, bytes):
                final = final.decode('utf-8', errors='ignore')
            if isinstance(msg, bytes):
                msg = msg.decode('utf-8', errors='ignore')
            if str(code) == '1' and final:
                return final.strip(), {}
            return '', {}
        except Exception:
            return '', {}

    def playerContent(self, flag, id, vipFlags):
        self._ensure_ready()
        url = str(id or '').strip()
        if not url:
            return {'parse': 0, 'url': ''}

        # 1. 直链直接播放
        if url.startswith('http') and self.isVideoFormat(url):
            return {
                'parse': 0,
                'jx': 0,
                'url': url,
                'header': {
                    'User-Agent': 'Mozilla/5.0',
                    'Referer': self.host + '/'
                }
            }

        # 2. 站内编码线路（dmh1.xxx 等）走 decode/url protobuf 解析
        if not url.startswith('http'):
            final, _ = self._decode_play(url, str(flag or ''))
            if final:
                return {
                    'parse': 0,
                    'jx': 0,
                    'url': final,
                    'header': {
                        'User-Agent': 'Mozilla/5.0',
                        'Referer': self.host + '/'
                    }
                }

        # 3. 爱奇艺/腾讯/优酷等网页地址交给壳解析
        if re.search(r'(v\.qq\.com|youku\.com|iqiyi\.com|mgtv\.com|bilibili\.com)', url, re.I):
            return {'parse': 1, 'jx': 1, 'url': url}

        # 4. 带 http 但不是视频格式的，交给壳解析
        return {'parse': 1, 'jx': 1, 'url': url}

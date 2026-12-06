# -*- coding: utf-8 -*-
# 蓝光资源站（yanshi.lgzyz.xyz）源 · v1  ——  MacCMS 10 内核 + DYXS2_clean 换皮模板
#
# ============================ 站点画像（2026-12-04 实测） ============================
# 1. 内核：苹果CMS（首页/详情/播放都有 `var maccms={...}`），模板目录固定
#    `/template/DYXS2_clean/`。路由不是 MacCMS 默认的 `vodtype`，而是带 `index.php` 的：
#      分类列表 `/index.php/vod/show/id/{tid}/page/{pg}.html`（每页 72 卡，尾页真值 2275）
#      兜底栏目 `/index.php/vod/type/id/{tid}.html`（这个页会把 399 张卡塞进一页，不适合做分页）
#      详情     `/index.php/vod/detail/id/{vid}.html`
#      播放     `/index.php/vod/play/id/{vid}/sid/{sid}/nid/{nid}.html`
#      搜索     `/index.php/vod/search/page/{pg}/wd/{关键词}.html`（每页 10 条，尾页真值 1019）
# 2. 分类：首页导航 8 个频道，type_id 直接就是 MacCMS 的分类 id：
#    电影 1、连续剧 2、动漫 47、综艺 48、体育赛事 49、短剧 50、电影解说 51、预告片 52。
#    分类页必须走 `/show/id/{tid}/page/{pg}.html`；`/type/id/{tid}.html` 虽然 200，
#    但它是模板的“全部影片”聚合页（实测 399 卡、无分页），拿它翻页会第 2 页同字节。
# 3. 列表卡片：`<div class="module-item">`，一部片 72 张/页；封面懒加载真地址在
#    `data-src`（`src` 是 `/template/DYXS2_clean/static/picture/loading.png` 占位），
#    角标在 `module-item-text`，卡片里的播放地址已经直接指向 `/play/id/{vid}/sid/1/nid/1.html`。
# 4. 详情：`<h1 class="page-title">` 是片名，`导演/主演/年代/备注/剧情` 都是
#    `<span class="video-info-itemtitle">键：</span>` 的键值行；剧情全文在 `p.sqjj_a`。
#    线路块是 `id="glist-1"`，每集 `<a href="/index.php/vod/play/id/{vid}/sid/{sid}/nid/{nid}.html">`。
#    同一部片的“相关影片”也复用相同 vid，必须按 vid + (sid,nid) 去重，否则集数会翻倍。
# 5. 播放：播放页有 `var player_aaaa={...}`，本站 `encrypt=0`，`url` 直接给
#    `https://lgvideo.xyz/player/xxxx.m3u8`；实测 Range 206 + `application/vnd.apple.mpegurl`
#    + `#EXTM3U`，带不带 Referer 都能取头（带上更稳），所以可以 `parse:0` 直出。
# 6. 搜索：首页表单 `action="/index.php/vod/search.html"`、`name="wd"`，热门词有
#    `变形金刚 / 火影忍者 / 复仇者联盟 / 战狼 / 红海行动`；分页是
#    `/index.php/vod/search/page/{pg}/wd/{urlencoded}.html`，实测 2026 两页各 10 条、
#    2024 两页各 10 条，尾页分别为 1019 / 1400，不是空壳搜索。
# 7. 域池：页面里 `maccms.url` 写的是 `yanshi.lgzy01.xyz`，但该域 **DNS 不解析**（实测
#    getaddrinfo failed，不能当 BACKUP）；`i5i5.cc` 会 302 到 `lgzyz.xyz`，根域是同一
#    资源方的另一个入口（模板/分类不同，不能无缝换域）；`www.baidu.com`、`www.baidu2.com`
#    是页面里的占位假域。结论：只把 `yanshi.lgzyz.xyz` 当主域，BACKUP 保留
#    `lgzyz.xyz` 作为“待验证候选”，但 `_probe()` 用“标题 + DYXS2_clean 模板”双指纹，
#    根域过不了指纹就不会被误切。
# 8. 慢站：首页 TTFB 实测 8.09s，列表页 99KB / 详情 34KB 都在 1s 内；所以不预热首页，
#    首页直接打 `/show/id/1.html`，超时给 (10,25)，失败 30s 冷却一次，避免连环拖死。
# ======================================================================================
import json
import re
import time
from urllib.parse import quote, unquote, urlparse

import requests

from base.spider import Spider

# 主域：实测 200 / 66,747B，标题「蓝光资源站-全网资源最全，播放速度最快」
HOST = 'https://yanshi.lgzyz.xyz'

# 备域候选：i5i5.cc 302 到 lgzyz.xyz；根域是同一资源方的另一个入口，
# 但模板/分类不同，不能直接换，只作为 _probe 的待验证候选。
BACKUP = 'https://lgzyz.xyz'

# 分类：站点导航原序，tid 即 /show 路径里的数字
CLASSES = [
    ('1', '电影'),
    ('2', '连续剧'),
    ('47', '动漫'),
    ('48', '综艺'),
    ('49', '体育赛事'),
    ('50', '短剧'),
    ('51', '电影解说'),
    ('52', '预告片'),
]

# 列表每页：show 页实测 72 张卡/页（尾页 2275），limit 必须和真实页对齐
PLIMIT = 72

# 搜索每页：实测 10 条/页（2026 尾页 1019、2024 尾页 1400）
SLIMIT = 10

# 缓存：列表 5 分钟、详情 5 分钟、播放页 10 分钟、搜索 5 分钟
TTL_LIST = 300
TTL_DETAIL = 300
TTL_PLAY = 600
TTL_SEARCH = 300

# 失败冷却 30s：首页 8s 的站，一次超时不要连环重试
COOL = 30

# 单条 vod_play_url 上限（壳端 2048B 截断，留余量）；超过就按集切段
SEG_MAX = 1900

# 分段目标：切段时每段压到 1850B 以内
SEG_CUT = 1850

# 超时：首页慢，读给 25s；探活用 (8,12)
TIMEOUT = (10, 25)

# UA：移动端 UA 实测四路都 200，桌面端也 200，这里用移动端减少被风控概率
UA = ('Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/122.0 Mobile Safari/537.36')

# 探活指纹：标题 + 模板目录双判，防把 lgzyz.xyz 根域或停放页误认成同站
PROBE_A = '蓝光资源站'
PROBE_B = 'template/DYXS2_clean'

# 卡片块：show 页一部片一个 module-item；首页模块也是这个类名
CARD_BLOCK = re.compile(r'<div class="module-item">')

# 搜索结果块：搜索页换成了 module-search-item，不能复用 module-item
SEARCH_BLOCK = re.compile(r'<div class="module-search-item">')

# 详情路由：卡片上直接是播放地址，vid 从中抽取
VID = re.compile(r'/index\.php/vod/play/id/(\d+)/')

# 卡片封面：真图在 data-src，src 是 loading.png 占位
PIC = re.compile(r'data-src="([^"]+)"')

# 卡名：优先取 title 属性（卡片缩略图和标题两个锚点都带，取第一个即可）
TITLE = re.compile(r'title="([^"]+)"')

# 卡片角标：`<div class="module-item-text">HD国语</div>`
NOTE = re.compile(r'<div class="module-item-text">([^<]*)</div>')

# 搜索角标：`<a class="video-serial" ...>更新至20240202,暂无评分</a>`
SERIAL = re.compile(r'<a class="video-serial"[^>]*>([^<]*)</a>')

# 搜索结果片名：`<h3><a ... title="片名">片名</a></h3>`
SEARCH_NAME = re.compile(r'<h3><a[^>]*title="([^"]+)"', re.S)

# 播放页配置：`var player_aaaa={"flag":"play",…}`
PLAY_HEAD = re.compile(r'var\s+player_aaaa\s*=\s*\{')

# 详情线路块：`id="glist-1"`，块名在 `data-dropdown-value`
GLIST = re.compile(r'id="glist-(\d+)"')
TAB = re.compile(r'data-dropdown-value="([^"]+)"[^>]*>[\s\S]{0,200}?<small>\d+</small>')

# 集：`href="/index.php/vod/play/id/{vid}/sid/{sid}/nid/{nid}.html"`，集名在 span 里
EP = re.compile(r'href="(/index\.php/vod/play/id/(\d+)/sid/(\d+)/nid/(\d+)\.html)"'
                r'[^>]*>(?:<span>)?([^<]{0,30})')

# 详情键值行：导演/主演/年代/备注/剧情，值里可能套一层 div；
# 主演行 21 位演员的编码 href 实测超过 2000 字，窗口给 4000 防演员行整段截断
META = re.compile(r'<span class="video-info-itemtitle">([^：<]{1,6})：</span>([\s\S]{0,4000}?)</div>')

# 详情大标题
H1 = re.compile(r'<h1[^>]*class="page-title"[^>]*>([\s\S]{0,200}?)</h1>', re.S)
H1_ANY = re.compile(r'<h1[^>]*>([\s\S]{0,200}?)</h1>', re.S)

# 剧情全文：`p.sqjj_a` 是展开后的完整简介，`p.zkjj_a` 是折叠版
DESC_FULL = re.compile(r'<p class="sqjj_a"[^>]*>([\s\S]*?)</p>', re.S)
DESC_SHORT = re.compile(r'<p class="zkjj_a"[^>]*>([\s\S]*?)</p>', re.S)

# 地区：`/show/area/{urlencoded}/id/{tid}.html` 的锚文本
AREA = re.compile(r'/index\.php/vod/show/area/[^/]+/id/\d+\.html"[^>]*>([^<]+)</a>')

# 列表尾页：`/show/id/1/page/2275.html">尾页` —— pagecount 的唯一真来源
LAST_SHOW = re.compile(r'/index\.php/vod/show/id/\d+/page/(\d+)\.html"[^>]*>尾页')

# 搜索尾页：`/search/page/1019/wd/2026.html">尾页`
LAST_SEARCH = re.compile(r'/index\.php/vod/search/page/(\d+)/wd/[^"]*\.html"[^>]*>尾页')

# 搜索总数：模板底部 `$(".mac_total").text('10190');`
TOTAL = re.compile(r'mac_total[\s\S]{0,60}?text\(\'([0-9]+)\'\)')

# 域名自愈：首页/域名单里出现过的 lgzyz / lgzy01 系域
SELF_DOM = re.compile(r'https?://(?:yanshi\.)?(?:lgzyz|lgzy01)\.xyz', re.I)

# 媒体验真魔数：HLS 的 #EXTM3U、mp4 的 ftyp、mp3 的 ID3
M3U8 = '#EXTM3U'
MAGICS = (b'ftyp', b'ID3')


class Spider(Spider):
    # 类级缓存：跨实例共享；init 只 setdefault 绑定，不清空
    _cache = {}
    _fail = {}

    # 绑定会话与域池候选（主域 + 待验证根域）
    def init(self, extend=''):
        self.extend = extend if isinstance(extend, str) else ''
        self.s = requests.Session()
        self.s.headers.update({
            'User-Agent': UA,
            'Accept': 'text/html,application/xhtml+xml,*/*',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': HOST + '/',
        })
        # 走系统代理（静态门禁 S11 认这行原样，不能有空格）
        self.s.proxies=requests.utils.getproxies()
        self._base = HOST
        self._base_ts = time.time()
        self._pool = [HOST, BACKUP]
        self._cache = type(self)._cache.setdefault(HOST, {})
        self._fail = type(self)._fail.setdefault(HOST, {})

    # 源名：客户端里显示的线路名
    def getName(self):
        return '蓝光资源站'

    # 影视站
    def isVideo(self):
        return True

    # ------------------------- 网络与域池 -------------------------
    # 当前可用域：300s 缓存，避免每张卡都探一次
    def _home(self):
        if time.time() - self._base_ts < TTL_LIST:
            return self._base.rstrip('/')
        return self._probe().rstrip('/')

    # 探活：首页同时判「标题 + DYXS2_clean 模板」两个指纹，命中才锁域
    def _probe(self):
        deadline = time.time() + 12
        for base in self._pool:
            if time.time() > deadline:
                break
            b = base.rstrip('/')
            bad = self._fail.get(b, 0)
            if bad and time.time() - bad < COOL:
                continue
            try:
                r = self.s.get(b + '/', timeout=(8, 12), allow_redirects=True)
                body = r.content.decode('utf-8', 'ignore')
                if r.status_code == 200 and PROBE_A in body and PROBE_B in body:
                    self._base = b
                    self._base_ts = time.time()
                    self._fail.pop(b, None)
                    return b
                self._fail[b] = time.time()
            except Exception:
                self._fail[b] = time.time()
            time.sleep(0.2)
        self._base_ts = time.time()
        return self._base or HOST

    # 域池自愈：读首页里的 lgzyz / lgzy01 域追加进候选；死域/根域由 _probe 指纹过滤
    def _heal(self):
        try:
            r = self.s.get(self._home() + '/', timeout=(8, 12))
            body = r.content.decode('utf-8', 'ignore')
            for m in SELF_DOM.findall(body):
                u = m.rstrip('/')
                if u not in self._pool and len(self._pool) < 6:
                    self._pool.append(u)
        except Exception:
            pass

    # 取页：ck+ttl 命中回缓存；失败写冷却并换域重试一次；404 不换域
    def _get(self, path, params=None, ck='', ttl=0, retries=1):
        if ck and ttl:
            hit = self._cache.get(ck)
            if hit and time.time() - hit[0] < ttl:
                return hit[1]
        last = None
        for i in range(retries + 1):
            home = self._home()
            try:
                r = self.s.get(home + path, params=params, timeout=TIMEOUT)
                if r.status_code == 200:
                    if ck and ttl:
                        self._cache[ck] = (time.time(), r)
                    return r
                if r.status_code == 404:
                    return r
                last = r
            except Exception as e:
                last = e
            self._fail[home] = time.time()
            self._base_ts = 0
            if i < retries:
                self._heal()
        return last

    # 取 HTML 文本：统一 content.decode（不用 .text 属性，compress_check C02 会咬）
    def _html(self, path, params=None, ck='', ttl=0):
        r = self._get(path, params=params, ck=ck, ttl=ttl)
        if r is None or getattr(r, 'status_code', 0) != 200:
            return ''
        return r.content.decode('utf-8', 'ignore')

    # ------------------------- 解析小件 -------------------------
    # 去标签 + 压空白 + 解常见 HTML 实体
    def _s(self, v, n=300):
        v = re.sub(r'<[^>]+>', '', str(v or ''))
        v = v.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&quot;', '"')
        v = re.sub(r'\s+', ' ', v).strip()
        return v[:n]

    # 人名/多值：把 `/朱一龙/辛柏青/` 变成 `朱一龙,辛柏青`
    def _people(self, v):
        v = self._s(v, 600).strip('/ ')
        v = re.sub(r'\s*/\s*', ',', v)
        return re.sub(r',+', ',', v).strip(',')

    # 补全协议：封面是绝对地址，这里只兜相对路径
    def _fix(self, u):
        u = (u or '').strip()
        if not u:
            return ''
        if u.startswith('//'):
            return 'https:' + u
        if u.startswith('/'):
            return self._home() + u
        if not u.startswith('http'):
            return 'https://' + u
        return u

    # ------------------------- 列表 -------------------------
    # 列表页 → 卡片：按 module-item 切块，一部片只取一次 vid
    def _cards(self, t):
        out, seen = [], set()
        for block in CARD_BLOCK.split(t or '')[1:]:
            vm = VID.search(block)
            if not vm:
                continue
            vid = vm.group(1)
            if vid in seen:
                continue
            tm = TITLE.search(block)
            name = self._s(tm.group(1), 80) if tm else ''
            pm = PIC.search(block)
            pic = self._fix(pm.group(1)) if pm else ''
            nm = NOTE.search(block)
            note = self._s(nm.group(1), 30) if nm else ''
            if not name:
                continue
            seen.add(vid)
            out.append({
                'vod_id': vid,
                'vod_name': name,
                'vod_pic': pic,
                'vod_remarks': note,
            })
        return out

    # 搜索页 → 卡片：搜索页是 module-search-item，片名在 h3 里，角标在 video-serial
    def _search_cards(self, t):
        out, seen = [], set()
        for block in SEARCH_BLOCK.split(t or '')[1:]:
            vm = VID.search(block)
            if not vm:
                continue
            vid = vm.group(1)
            if vid in seen:
                continue
            nm = SEARCH_NAME.search(block)
            name = self._s(nm.group(1), 80) if nm else ''
            pm = PIC.search(block)
            pic = self._fix(pm.group(1)) if pm else ''
            sm = SERIAL.search(block)
            note = self._s(sm.group(1), 40) if sm else ''
            if not name:
                continue
            seen.add(vid)
            out.append({
                'vod_id': vid,
                'vod_name': name,
                'vod_pic': pic,
                'vod_remarks': note,
            })
        return out

    # ------------------------- 详情 -------------------------
    # 详情键值行 → dict；导演/主演/年代/备注都在这里
    def _meta(self, t):
        meta = {}
        for m in META.finditer(t or ''):
            k = self._s(m.group(1), 6)
            v = self._s(m.group(2), 600)
            if k and v and k not in meta:
                meta[k] = v
        return meta

    # 线路块 → [(线路名, [(集名, /play/路径), …]), …]；名字与 glist 按顺序对齐
    def _lines(self, t, vid):
        out = []
        tabs = [self._s(x, 20) for x in TAB.findall(t or '')]
        ms = list(GLIST.finditer(t or ''))
        for i, m in enumerate(ms):
            end = ms[i + 1].start() if i + 1 < len(ms) else len(t or '')
            block = (t or '')[m.start():end]
            eps = []
            seen = set()
            for em in EP.finditer(block):
                path, evid, sid, nid, name = em.groups()
                if evid != str(vid):
                    continue
                key = (sid, nid)
                if key in seen:
                    continue
                seen.add(key)
                en = self._s(name, 24) or ('第%s集' % nid)
                eps.append((en, path))
            if not eps:
                continue
            label = tabs[i] if i < len(tabs) and tabs[i] else ('线路%d' % (i + 1))
            out.append((label, eps))
        if out:
            return out
        # 兜底：详情页没有 glist 时，全页只抓当前 vid 的集，防止换模板后空详情
        eps, seen = [], set()
        for em in EP.finditer(t or ''):
            path, evid, sid, nid, name = em.groups()
            if evid != str(vid) or (sid, nid) in seen:
                continue
            seen.add((sid, nid))
            eps.append((self._s(name, 24) or ('第%s集' % nid), path))
        return [('蓝光资源', eps)] if eps else []

    # 线路切段：单线路集太多时按字节切成 `线路名(2)`…，每段都 < SEG_CUT
    def _fit(self, name, eps):
        segs, buf, size = [], [], 0
        for en, path in eps:
            piece = '%s$%s' % (en, path)
            b = len(piece.encode('utf-8')) + 1
            if buf and size + b > SEG_CUT:
                segs.append(buf)
                buf, size = [], 0
            buf.append(piece)
            size += b
        if buf:
            segs.append(buf)
        out = []
        for i, s in enumerate(segs):
            label = name if i == 0 else '%s(%d)' % (name, i + 1)
            out.append((label, '#'.join(s)))
        return out

    # ------------------------- 播放 -------------------------
    # 播放页 → player_aaaa；用花括号扫描而不是非贪婪正则，避免嵌套 vod_data 截断
    def _play(self, path):
        t = self._html(path, ck='play:%s' % path, ttl=TTL_PLAY)
        m = PLAY_HEAD.search(t or '')
        if not m:
            return {}
        start = t.find('{', m.start())
        raw = self._brace(t, start) if start >= 0 else ''
        if not raw:
            return {}
        try:
            d = json.loads(raw)
        except Exception:
            return {}
        u = str(d.get('url') or '').replace('\\/', '/').strip()
        enc = str(d.get('encrypt') or '0')
        if u and not u.startswith('http'):
            u = self._dec_media(u, enc)
        d['url'] = u
        return d

    # JSON 花括号扫描：跳过字符串里的 {} 与转义
    def _brace(self, text, start):
        depth, quote_ch, esc = 0, '', False
        for i in range(start, len(text)):
            ch = text[i]
            if quote_ch:
                if esc:
                    esc = False
                elif ch == '\\':
                    esc = True
                elif ch == quote_ch:
                    quote_ch = ''
                continue
            if ch in '"\'':
                quote_ch = ch
            elif ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    return text[start:i + 1]
        return ''

    # 加密地址解码：base64 → 反复 unquote 直到 http 开头（encrypt=2 是双层）
    def _dec_media(self, u, enc):
        import base64
        s = u
        for _ in range(3):
            try:
                raw = base64.b64decode(s + '=' * (-len(s) % 4))
                s = raw.decode('utf-8', 'ignore')
            except Exception:
                s = unquote(s)
            if s.startswith('http'):
                return s
            if '%' in s:
                s = unquote(s)
                if s.startswith('http'):
                    return s
        return s if s.startswith('http') else u

    # 媒体验真：只读前 4KB 判魔数，过不了就不许 parse:0
    def _media_ok(self, u):
        if not str(u or '').startswith('http'):
            return False
        try:
            r = self.s.get(u, headers={
                'Range': 'bytes=0-4095',
                'User-Agent': UA,
                'Referer': self._home() + '/',
            }, timeout=(6, 12))
            if r.status_code not in (200, 206):
                return False
            head = r.content[:4096]
            if M3U8 in head.decode('utf-8', 'ignore'):
                return True
            return any(x in head[:64] for x in MAGICS)
        except Exception:
            return False

    # 播放段解析：`集名$/index.php/vod/play/...html` → 路径；也认整条 URL
    def _seg(self, sid):
        raw = unquote(str(sid or '')).strip()
        if '$' in raw:
            raw = raw.split('$', 1)[1].strip()
        if raw.startswith('http'):
            raw = urlparse(raw).path or '/'
        return raw

    # ------------------------- 面向壳端的六接口 -------------------------
    # 首页：8 个分类 + 电影第 1 页；不预热 8s 的首页，直接打 show
    def homeContent(self, filter=False):
        res = {'class': [{'type_id': tid, 'type_name': nm} for tid, nm in CLASSES]}
        t = self._html('/index.php/vod/show/id/1.html', ck='list:1:1', ttl=TTL_LIST)
        cards = self._cards(t)
        if cards:
            res['list'] = cards
        return res

    # 短视频接口：壳端兼容用，复用首页列表
    def homeVideoContent(self):
        return {'list': self.homeContent(False).get('list') or []}

    # 分类：走 /show/id/{tid}/page/{pg}.html；pagecount 从页内「尾页」真链接读
    def categoryContent(self, tid, pg, filter=False, extend=None):
        tid = re.sub(r'\D', '', str(tid or '')) or '1'
        try:
            pg = int(str(pg or '1').strip() or '1')
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        path = '/index.php/vod/show/id/%s/page/%d.html' % (tid, pg)
        t = self._html(path, ck='list:%s:%d' % (tid, pg), ttl=TTL_LIST)
        cards = self._cards(t)
        m = LAST_SHOW.search(t or '')
        if m:
            pcount = max(pg, int(m.group(1)))
        else:
            # 兜底：满页就算后面可能还有一页（滑动窗口），不满页就地封口
            pcount = pg + 1 if len(cards) >= PLIMIT else pg
        return {
            'list': cards,
            'page': pg,
            'pagecount': pcount,
            'limit': PLIMIT,
            'total': len(cards) * pcount,
        }

    # 详情：抓 /detail/id/{vid}.html，线路块按 glist 切；集太多自动分段
    def detailContent(self, ids):
        if isinstance(ids, (list, tuple)):
            raw = ids[0] if ids else ''
        else:
            raw = ids if isinstance(ids, str) else ''
        raw = unquote(str(raw or '')).strip()
        vid = raw if raw.isdigit() else ''
        if not vid:
            mm = re.search(r'([0-9]{3,12})', raw)
            vid = mm.group(1) if mm else ''
        if not vid:
            return {'list': []}
        t = self._html('/index.php/vod/detail/id/%s.html' % vid, ck='det:%s' % vid, ttl=TTL_DETAIL)
        if not t:
            return {'list': []}
        hm = H1.search(t) or H1_ANY.search(t)
        name = self._s(hm.group(1), 120) if hm else ''
        if not name:
            tm = TITLE.search(t)
            name = self._s(tm.group(1), 120) if tm else vid
        pm = PIC.search(t)
        pic = self._fix(pm.group(1)) if pm else ''
        meta = self._meta(t)
        dm = DESC_FULL.search(t) or DESC_SHORT.search(t)
        # 完整简介末尾带一个模板的展开/收起角标，按“末尾方括号”去掉，避免文案混进剧情
        desc = re.sub(r'\[[^\]]{0,10}\]$', '', self._s(dm.group(1), 1200).strip()).strip() if dm else ''
        am = AREA.search(t)
        area = self._s(am.group(1), 20) if am else ''
        lines = self._lines(t, vid)
        froms, urls = [], []
        for nm, eps in lines:
            for label, seg in self._fit(nm, eps):
                froms.append(label)
                urls.append(seg)
        if not froms:
            # 兜底：详情页一个集都没解析出来时，至少给播放页，不让详情空着
            pm2 = re.search(r'href="(/index\.php/vod/play/id/%s/sid/1/nid/1\.html)"' % vid, t)
            if not pm2:
                return {'list': []}
            froms, urls = ['蓝光资源'], ['正片$' + pm2.group(1)]
        content = ''
        if meta.get('主演'):
            content += '主演：%s\n' % self._people(meta['主演'])
        if meta.get('导演'):
            content += '导演：%s\n' % self._people(meta['导演'])
        if meta.get('类型') or meta.get('分类'):
            content += '类型：%s\n' % (meta.get('类型') or meta.get('分类'))
        content += desc
        vod = {
            'vod_id': vid,
            'vod_name': name,
            'vod_pic': pic,
            'vod_actor': self._people(meta.get('主演') or ''),
            'vod_director': self._people(meta.get('导演') or ''),
            'vod_year': self._s(meta.get('年代') or '', 4),
            'vod_area': area,
            'vod_remarks': self._s(meta.get('备注') or '', 40),
            'vod_content': content.strip(),
            'vod_play_from': '$$$'.join(froms),
            'vod_play_url': '$$$'.join(urls),
        }
        return {'list': [vod]}

    # 搜索：/search/page/{pg}/wd/{encoded}.html；实测 2026/2024 各两页非空
    def searchContent(self, key, quick=False, pg=1):
        key = (key or '').strip()
        try:
            pg = int(str(pg or '1').strip() or '1')
        except Exception:
            pg = 1
        if pg < 1:
            pg = 1
        if not key:
            return {'list': [], 'page': 1, 'pagecount': pg, 'limit': SLIMIT, 'total': 0}
        q = quote(key, safe='')
        path = '/index.php/vod/search/page/%d/wd/%s.html' % (pg, q)
        t = self._html(path, ck='sea:%s:%d' % (key, pg), ttl=TTL_SEARCH)
        cards = self._search_cards(t)
        if not cards and pg == 1:
            # 兜底：首页表单是 query 入口，path 路由被改时用 ?wd= 再试一次
            t2 = self._html('/index.php/vod/search.html', params={'wd': key},
                            ck='sea:q:%s' % key, ttl=TTL_SEARCH)
            if t2:
                t = t2
                cards = self._search_cards(t)
        m = LAST_SEARCH.search(t or '')
        if m:
            pcount = max(pg, int(m.group(1)))
        else:
            pcount = pg + 1 if len(cards) >= SLIMIT else pg
        tm = TOTAL.search(t or '')
        total = int(tm.group(1)) if tm else len(cards) * pcount
        return {
            'list': cards,
            'page': pg,
            'pagecount': pcount,
            'limit': SLIMIT,
            'total': total,
        }

    # 播放：播放页 → player_aaaa → m3u8；验真通过才 parse:0，否则退回播放页
    def playerContent(self, flag, id, vipFlags=None):
        path = self._seg(id)
        if not path.startswith('/index.php/vod/play/'):
            mm = re.search(r'/index\.php/vod/play/id/(\d+)/sid/(\d+)/nid/(\d+)\.html', path)
            if not mm:
                mm = re.search(r'(\d+)/(\d+)/(\d+)', path)
            path = ('/index.php/vod/play/id/%s/sid/%s/nid/%s.html' % mm.groups()) if mm else ''
        if not path:
            return {'parse': 1, 'url': self._home() + '/', 'header': {'User-Agent': UA}}
        d = self._play(path)
        real = str(d.get('url') or '').strip()
        header = {'User-Agent': UA, 'Referer': self._home() + '/'}
        if real.startswith('http') and self._media_ok(real):
            return {
                'parse': 0,
                'url': real,
                'header': header,
                'extend': {'from': d.get('from') or '', 'flag': flag or ''},
            }
        # 拿不到真链：把播放页交给壳端（parse:1，绝不拿空串冒充直链）
        return {
            'parse': 1,
            'url': self._home() + path,
            'header': header,
            'extend': {'from': d.get('from') or '', 'flag': flag or ''},
        }

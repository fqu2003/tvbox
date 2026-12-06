# -*- coding: utf-8 -*-
# 站点：https://www.malaitv.com        马来影视（Malai TV / 菲菲CMS 魔改 stui 主题）
# 路线：标准 HTML + 播放页 JSON —— 首页/分类/详情/播放全部读服务端源码；
#       列表 /{channel}/p{pg}.html、详情 /video/{vid}.html、播放 /video/play/{vid}-{sid}-{eid}.html
# 生成：2026-12-03   维护：Doubao
# 依赖：requests（壳端自带）+ base.spider；仅标准库，无 lxml / bs4
# 接口：homeContent / homeVideoContent / categoryContent / detailContent / searchContent
#       playerContent / localProxy
# vod_id：纯数字 vid（如 95305）
# 播放 id：vid-sid-eid 三段（如 95305-1-1），点击时才进播放页解析 cms_player
# 广告规避：只解析播放页里的 cms_player 对象，不执行任何外部广告 JS，也不把
#           d.darvghqyq.site / dplayer.top 等广告域名当资源；详情页选集列表在 HTML 注释里，
#           普通 DOM 解析会丢，必须对原始源码做正则。
# 域池：规范域 www.malaitv.com；malaitv.com 实测 301 回主域，是同站别名；
#       m.malaitv.com、malaitv.net、malai.tv 实测 DNS 不解析，不放进候选。
# 已知：搜索是 /vod-search-wd-{关键词}.html 单页结果（实测“圣诞”19 条，无分页参数）；
#       详情页选集区被服务端包在 <!-- --> 注释中；播放页只有一条默认线路，sid 恒为 1。

import html as html_lib
import json
import re
import time
from urllib.parse import quote, unquote, urljoin, urlparse

import requests
from base.spider import Spider


class Spider(Spider):
    # ---------------------------------------------------------------- 基本常量
    # 入口域：用户给的主域；init 只绑定种子，不在启动时全量探域
    HOST = 'https://www.malaitv.com'
    # 备用域：malaitv.com 实测 301 到 www，是官方别名；保留字段方便换域
    BACKUP = 'https://malaitv.com'
    NAME = '马来影视'
    # 单页条数：分类页实测固定 30 条，首页 48 条（4 个模块），total 按 30 推算
    LIMIT = 30
    # 单条 vod_play_url 上限：客户端按 2048B 截断，留 150B 余量后按集切段
    SEG = 1900
    # 页面缓存 TTL：首页/分类/详情/播放共用，重复打开同一集直接命中
    TTL = 300
    # 失败冷却：失败后 30s 内直接返回空，避免整页反复重试拖死
    FAIL_TTL = 30
    # 单请求超时：站点常态 1s 内回，慢时段留 15s 读超时
    TIMEOUT = (5, 15)
    UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
          '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    # 分类：站点 llms.txt 与导航都明确只有这四个频道，别自己造短剧/纪录片入口
    CLASSES = [
        {'type_id': 'dianying', 'type_name': '电影'},
        {'type_id': 'dianshi', 'type_name': '电视'},
        {'type_id': 'dongman', 'type_name': '动漫'},
        {'type_id': 'zongyi', 'type_name': '综艺'},
    ]
    # 数字 tid 兼容壳端旧配置；源内部一律用 slug 拼路径
    TID_ALIAS = {'1': 'dianying', '2': 'dianshi', '3': 'dongman', '4': 'zongyi'}
    # 播放线路名：站点详情页没有可见线路标签，统一叫“马来线路”；多 sid 时自动加序号
    PLAY_FROM = '马来线路'
    # 探活靶子：/sitemap.xml 只有 945B，含 /video/ 与 /dianying/ 指纹，比首页 59KB 省带宽
    ALIVE_PATH = '/sitemap.xml'
    # 换域总预算：候选只有 2 个，主要防串行探活拖死
    BUDGET = 8
    # 广告域名：播放页外部 JS 会弹层/跳转，这些域名只用于过滤，绝不请求
    AD_HOSTS = ('darvghqyq.site', 'dplayer.top', 'googlesyndication',
                'doubleclick.net', 'ads.', 'adservice.')

    # ---------------------------------------------------------------- 类级共享
    # 缓存/冷却按域分组：换域后不能命中旧域缓存，否则看着“新域也没数据”
    _CACHE = {}
    _FAIL = {}
    _PROBED = {}
    _MED = {}
    _TRUST = {}

    # 初始化：绑定 session、超时、可选的 extend.proxy；只读不探，首页首请求不额外花时间
    def init(self, extend=''):
        # 启动：只绑定 session/请求头/缓存表；不在这里重置缓存，也不做全量域池探活
        seed = self.HOST
        proxy = ''
        if isinstance(extend, dict):
            seed = str(extend.get('host') or seed).strip().rstrip('/')
            proxy = str(extend.get('proxy') or '').strip()
        else:
            s = str(extend or '').strip()
            if s.startswith('{'):
                try:
                    cfg = json.loads(s)
                    seed = str(cfg.get('host') or seed).strip().rstrip('/')
                    proxy = str(cfg.get('proxy') or '').strip()
                except Exception:
                    seed = self.HOST
            elif s.startswith('http'):
                seed = s.rstrip('/')
        if not seed.startswith('http'):
            seed = self.HOST

        self.session = requests.Session()
        # trust_env=False：不吃系统 http_proxy；壳端要代理必须走 extend.proxy
        self.session.trust_env = False
        self.session.verify = False
        if proxy:
            self.session.proxies = {'http': proxy, 'https': proxy}
        self.UA = type(self).UA
        self.base = seed
        self._HOST = ''
        self._HT = 0.0
        self._SEQ = 0
        self._rebind(seed)
        return None

    # 源名：与文件名一致，壳端列表里显示的就是它
    def getName(self):
        return self.NAME

    # ================================================================= 六个接口
    def homeContent(self, filter):
        # 首页：返回 4 个真实导航分类 + 首页卡片；filters 留空，站点没有可枚举筛选参数
        # 返回 {class, filters, list}，list 复用 homeVideoContent 的解析结果
        return {'class': list(self.CLASSES), 'filters': {}, 'list': self.homeVideoContent()['list']}

    # 首页列表：抓首页 59KB，按 stui-vodlist__item 前缀切卡片；不逐条进详情补字段
    # 返回 {list}；首页请求失败时返回空列表，不把整源拖崩
    def homeVideoContent(self):
        text = self._get('/')
        items = self._cards(text)
        return {'list': items[:48]}

    # 分类：tid 是 dianying/dianshi/dongman/zongyi（兼容 1~4）；真实分页 /{tid}/p{pg}.html
    # 返回 {page, pagecount, limit, total, list}；pagecount 读分页条最大页码，不伪造
    def categoryContent(self, tid, pg, filter, extend):
        page = self._pg(pg)
        t = str(tid or 'dianying').strip().lower()
        t = self.TID_ALIAS.get(t, t)
        if t not in ('dianying', 'dianshi', 'dongman', 'zongyi'):
            t = 'dianying'
        text = self._get('/%s/p%d.html' % (t, page))
        items = self._cards(text)
        mx = self._pager_max(text, t)
        # 分页条给出真实末页；末页没有分页条时用满页滑动窗口兜底。
        # 站点对越界页会回“空列表 + 当前页码”，p148 的分页条仍写 148，必须按空页回退到 147
        pc = mx if mx else (page + 1 if len(items) >= self.LIMIT else page)
        if page > 1 and not items:
            pc = max(1, min(pc, page - 1))
        if page > pc:
            items = []
        return {'page': page, 'pagecount': pc, 'limit': self.LIMIT,
                'total': pc * self.LIMIT, 'list': items[:self.LIMIT]}

    # 详情：/video/{vid}.html 一页给全字段 + 选集区；选集在 HTML 注释里，必须正则取原文
    # 返回 {list:[vod]}；线路按页面出现顺序，sid 变化才拆线路，不按 tab 序号猜
    def detailContent(self, ids):
        key = ids[0] if isinstance(ids, (list, tuple)) and ids else ids
        vid = self._vid(key)
        if not vid:
            return {'list': []}
        text = self._get('/video/%s.html' % vid)
        if not text:
            return {'list': []}
        vod = self._detail(text, vid)
        if not vod.get('vod_name'):
            return {'list': []}
        lines = self._detail_lines(text, vid)
        if lines:
            vod['vod_play_from'] = '$$$'.join(x[0] for x in lines)
            vod['vod_play_url'] = '$$$'.join(x[1] for x in lines)
        else:
            # 没有在线线路时保留详情，两个播放字段都为空，壳端会显示“暂无播放源”
            vod['vod_play_from'] = ''
            vod['vod_play_url'] = ''
        return {'list': [vod]}

    # 搜索：/vod-search-wd-{quote(key)}.html；实测单页结果，没有分页条也不接受 page 参数
    # 返回 {page, pagecount, limit, total, list}；total 用本页真实条数，不填 99/999
    def searchContent(self, key, quick, pg='1'):
        page = self._pg(pg)
        kw = str(key or '').strip()
        if not kw:
            return {'page': page, 'pagecount': 1, 'limit': self.LIMIT, 'total': 0, 'list': []}
        # 搜索只支持第 1 页；第 2 页直接空，不能把同一页结果重复喂给壳端
        if page > 1:
            return {'page': page, 'pagecount': 1, 'limit': self.LIMIT, 'total': 0, 'list': []}
        text = self._get('/vod-search-wd-%s.html' % quote(kw, safe=''))
        items = self._cards(text)
        return {'page': 1, 'pagecount': 1, 'limit': self.LIMIT,
                'total': len(items), 'list': items[:self.LIMIT]}

    # 播放：id 是 vid-sid-eid；进 /video/play/{vid}-{sid}-{eid}.html，从源码里的
    # cms_player JSON 取真实媒体地址；只认 cms_player，不碰页面广告脚本和广告域名
    def playerContent(self, flag, id, vipFlags):
        raw = str(id or '').strip()
        if '$' in raw:
            raw = raw.rsplit('$', 1)[1].strip()
        if raw.startswith('http'):
            # 直给媒体链时也验一次；直给播放页则回落到下方解析
            if re.search(r'\.(m3u8|mp4|flv)(?:[?#]|$)', raw, re.I):
                return self._play_result(raw)
            text = self._get(raw)
            return self._play_from_text(text, raw)
        m = re.search(r'(\d+)[-: ](\d+)[-: ](\d+)', raw)
        if not m:
            return {'parse': 1, 'jx': 1, 'url': '', 'playUrl': '', 'header': ''}
        vid, sid, eid = m.group(1), m.group(2), m.group(3)
        play_url = '%s/video/play/%s-%s-%s.html' % (self.base.rstrip('/'), vid, sid, eid)
        text = self._get(play_url)
        return self._play_from_text(text, play_url)

    # 图片代理：壳端传 url= 时复用 session 取完整二进制；空 body 一律 404，绝不返 200 空图
    def localProxy(self, param):
        text = str(param or '')
        m = re.search(r'(?:^|[?&])url=([^&]+)', text)
        if not m:
            return [404, 'text/plain', b'']
        url = unquote(m.group(1))
        if not url.startswith('http'):
            return [404, 'text/plain', b'']
        code, ctype, data = self._req(url)
        if code not in (200, 206) or not data:
            return [404, 'text/plain', b'']
        return [200, ctype or 'application/octet-stream', data]

    # ================================================================= 请求与域池
    def _get(self, path, hard=True):
        # 所有 HTML 请求的统一入口：拼 URL → 缓存/冷却 → 网络级失败换域 → 返回文本
        url = path if str(path).startswith('http') else self.base.rstrip('/') + str(path)
        ck = 'html|' + url
        hit = self._CACHE.get(ck)
        if hit and time.time() - hit[0] < self.TTL:
            return hit[1]
        exp = self._FAIL.get(ck)
        if exp and time.time() < exp:
            return ''
        for attempt in (0, 1):
            try:
                r = self.session.get(url, headers=self.headers, timeout=self.TIMEOUT,
                                     verify=False, allow_redirects=True,
                                     proxies=self.session.proxies or None)
            except Exception:
                if hard and attempt == 0:
                    new = self._mark_host()
                    if new and new != self.base:
                        return self._get(path, hard=False)
                self._FAIL[ck] = time.time() + self.FAIL_TTL
                return ''
            raw = r.content or b''
            code = r.status_code
            # 兼容偶发 zstd：识别 28 B5 2F FD 后用 ?cb= 破缓存再取一次，
            # 拿不到明文就判失败，绝不把乱码当正文解析
            if raw[:4] == b'\x28\xb5\x2f\xfd':
                bust = url + ('&' if '?' in url else '?') + 'cb=%d' % int(time.time() * 1000)
                try:
                    r = self.session.get(bust, headers=self.headers, timeout=self.TIMEOUT,
                                         verify=False, allow_redirects=True,
                                         proxies=self.session.proxies or None)
                    raw = r.content or b''
                    code = r.status_code
                except Exception:
                    raw = b''
                    code = 0
            body = raw.decode('utf-8', 'replace')
            if code not in (200, 206):
                self._FAIL[ck] = time.time() + self.FAIL_TTL
                if hard and code >= 500:
                    self._seq_fail()
                return ''
            if len(self._CACHE) > 400:
                self._CACHE.clear()
            self._CACHE[ck] = (time.time(), body)
            self._SEQ = 0
            return body
        self._FAIL[ck] = time.time() + self.FAIL_TTL
        return ''

    def _seq_fail(self):
        # 连续两次网络级失败才换域：单次抖动就换域会把好域换掉
        self._SEQ += 1
        if self._SEQ >= 2:
            self._SEQ = 0
            self._mark_host()

    def _cands(self):
        # 候选域：主域 + 官方裸域；m./net/tv 实测 DNS 不解析，不放进池
        out = []
        for h in (self.HOST, self.BACKUP):
            h = str(h or '').rstrip('/')
            if h and h not in out:
                out.append(h)
        return out

    def _alive(self, host):
        # 探活只打 /sitemap.xml（945B），检查 /video/ 与 /dianying/ 指纹；
        # 成功 300s、失败 30s 缓存，失败缓存太久会把瞬时限流的好域判死
        host = str(host or '').rstrip('/')
        if not host.startswith('http'):
            return False
        key = host + ':t'
        hit = type(self)._PROBED.get(key)
        if hit:
            ttl = 300 if type(self)._PROBED.get(host + ':r') else 30
            if time.time() - hit < ttl:
                return bool(type(self)._PROBED.get(host + ':r'))
        ok = False
        try:
            r = self.session.get(host + self.ALIVE_PATH, headers={'User-Agent': self.UA},
                                 timeout=(3, 6), verify=False, allow_redirects=True,
                                 proxies=self.session.proxies or None)
            body = (r.content or b'').decode('utf-8', 'replace')
            ok = r.status_code == 200 and '/video/' in body and '/dianying/' in body
        except Exception:
            ok = False
        type(self)._PROBED[key] = time.time()
        type(self)._PROBED[host + ':r'] = ok
        return ok

    def _pick_host(self, full=False):
        # 选域：启动只认种子（不探）；判定域失效时才全量探活，按候选顺序取第一个活域
        now = time.time()
        if self._HOST and now - self._HT < 600:
            return self._HOST
        cands = self._cands()
        if not full:
            self._HOST, self._HT = cands[0], now
            return cands[0]
        pick = ''
        used = 0
        for i, h in enumerate(cands):
            # 域池探活之间留 1s：站点有外部广告脚本，短时间多域多请求容易被判异常
            if i:
                time.sleep(1.0)
            if used >= self.BUDGET:
                break
            used += 1
            if self._alive(h):
                pick = h
                break
        if not pick:
            pick = cands[0]
        self._HOST, self._HT = pick, time.time()
        return pick

    def _mark_host(self):
        # 换域三件套：base + headers + 缓存表按新域分组；只清 _HOST 不改 base 等于假换域
        bad = self.base
        self._HOST = ''
        self._HT = 0.0
        new = self._pick_host(full=True)
        if new and new != bad:
            self._rebind(new)
        return new

    def _rebind(self, host):
        # 绑定当前域：base / 请求头 / 两张表。探活表跨域共享，不重绑
        host = str(host or self.HOST).rstrip('/')
        self.base = host
        self.headers = {'User-Agent': self.UA, 'Referer': host + '/',
                        'Accept': 'text/html,application/xhtml+xml',
                        'Accept-Encoding': 'gzip, deflate'}
        self.session.headers.update(self.headers)
        self._CACHE = type(self)._CACHE.setdefault(host, {})
        self._FAIL = type(self)._FAIL.setdefault(host, {})

    # ================================================================= 列表解析
    def _cards(self, text):
        # 卡片按 <li class="stui-vodlist__item" 前缀切；首页 48 条、分类 30 条、搜索 19 条
        # 标题优先取 stui-vodlist__title 的 title 属性，其次取缩略图 title，最后 alt
        out, seen = [], set()
        blocks = str(text or '').split('<li class="stui-vodlist__item"')[1:]
        for blk in blocks:
            m = re.search(r'href="/video/(\d+)\.html"', blk)
            if not m:
                continue
            vid = m.group(1)
            if vid in seen:
                continue
            name = ''
            nm = re.search(r'<h2[^>]*class="stui-vodlist__title"[^>]*>[\s\S]*?<a[^>]*title="([^"]+)"', blk)
            if not nm:
                nm = re.search(r'<a[^>]*class="stui-vodlist__thumb"[^>]*title="([^"]+)"', blk)
            if nm:
                name = self._txt(nm.group(1))
            if not name:
                am = re.search(r'<img[^>]*alt="([^"]+)"', blk)
                name = self._txt(am.group(1)) if am else ''
            # 标题属性里常带一段演员表，用第一个逗号前的主标题，防止列表名过长
            if ',' in name:
                name = name.split(',', 1)[0].strip()
            if not name:
                continue
            pic = ''
            pm = re.search(r'data-original="([^"]+)"', blk)
            if not pm:
                pm = re.search(r'data-src="([^"]+)"', blk)
            if pm:
                pic = self._pic(pm.group(1))
            rm = re.search(r'<span class="pic-text[^"]*"[^>]*>([^<]*)</span>', blk)
            remarks = self._txt(rm.group(1)) if rm else ''
            seen.add(vid)
            out.append({'vod_id': vid, 'vod_name': name.replace('|', ' ').strip(),
                        'vod_pic': pic, 'vod_remarks': remarks})
        return out

    def _pager_max(self, text, tid):
        # 分类页分页条给的是 /dianying/p1.html ... /dianying/p147.html；取最大值做 pagecount
        pages = re.findall(r'/%s/p(\d+)\.html' % re.escape(str(tid)), str(text or ''))
        return max(int(x) for x in pages) if pages else 0

    # ================================================================= 详情解析
    def _detail(self, text, vid):
        # 详情字段：h1.title 标题；data-original 封面；类型/地区/年份在同一行；
        # 主演/导演各一行；完整简介在 stui-content__desc；datePublished 可补 pubdate
        title = ''
        tm = re.search(r'<h1[^>]*class="title"[^>]*>([\s\S]*?)</h1>', text)
        if tm:
            title = self._txt(tm.group(1))
        pic = ''
        pm = re.search(r'<div class="stui-content__thumb">([\s\S]*?)</div>', text)
        if pm:
            im = re.search(r'data-original="([^"]+)"', pm.group(1))
            if im:
                pic = self._pic(im.group(1))
        type_name = self._label_link(text, '类型')
        area = self._label_text(text, '地区')
        year = self._label_text(text, '年份')
        actor = self._data_line(text, '主演')
        director = self._data_line(text, '导演')
        desc = ''
        dm = re.search(r'<div class="stui-content__desc">([\s\S]*?)</div>', text)
        if dm:
            desc = self._txt(dm.group(1))
        if not desc:
            dm = re.search(r'<p class="desc[^"]*"[^>]*>([\s\S]*?)</p>', text)
            if dm:
                desc = re.sub(r'^\s*简介[：:]\s*', '', self._txt(dm.group(1)))
                desc = re.sub(r'\s*详细\s*>?\s*$', '', desc)
        pub = ''
        pm2 = re.search(r'"datePublished"\s*:\s*"([^"]+)"', text)
        if pm2:
            pub = pm2.group(1)
        return {
            'vod_id': vid,
            'vod_name': title,
            'vod_pic': pic,
            'type_name': type_name,
            'vod_year': year,
            'vod_area': area,
            'vod_actor': actor,
            'vod_director': director,
            'vod_content': desc,
            'vod_pubdate': pub,
            'vod_remarks': '',
        }

    def _label_link(self, text, label):
        # 形如 类型：</span><a href="/dongman/p1.html">动漫</a>
        m = re.search(r'%s[：:]\s*</span>\s*<a[^>]*>([\s\S]*?)</a>' % label, text)
        return self._txt(m.group(1)) if m else ''

    def _label_text(self, text, label):
        # 形如 地区：</span>中国大陆<span class="split-line">
        m = re.search(r'%s[：:]\s*</span>([^<]*)' % label, text)
        return self._txt(m.group(1)) if m else ''

    def _data_line(self, text, label):
        # 形如 <p class="data"><span>主演：</span><a ...>未知</a></p>
        m = re.search(r'<p class="data"><span>%s[：:]\s*</span>([\s\S]*?)</p>' % label, text)
        return self._txt(m.group(1)) if m else ''

    def _detail_lines(self, text, vid):
        # 选集区被 <!-- --> 包住，普通 DOM 会整块丢掉；按 stui-content__playlist 切原始源码
        # 同一个 sid 归一条线路；多 sid 按页面顺序输出，名称为 马来线路 / 马来线路2…
        raw = str(text or '')
        groups, seen_eps = [], set()
        blocks = raw.split('stui-content__playlist')[1:]
        for blk in blocks:
            end = blk.find('</ul>')
            part = blk[:end] if end >= 0 else blk
            eps = []
            for em in re.finditer(r'href="/video/play/(\d+)-(\d+)-(\d+)\.html"[\s\S]*?>(.*?)</a>', part):
                triple = (em.group(1), em.group(2), em.group(3))
                if triple in seen_eps:
                    continue
                label = ''
                ttm = re.search(r'title="([^"]+)"', em.group(0))
                if ttm:
                    label = self._txt(ttm.group(1))
                if not label:
                    label = self._txt(em.group(4))
                label = re.sub(r'\s*详细\s*>?\s*$', '', label).strip()
                if not label or label in ('立即播放', '点击播放'):
                    label = '第%d集' % (len(eps) + 1)
                eps.append((label, triple))
                seen_eps.add(triple)
            if not eps:
                continue
            sid = eps[0][1][1]
            # 同一 sid 已在前面出现时合并，避免详情页重复渲染同一面板
            merged = False
            for g in groups:
                if g[0] == sid:
                    g[1].extend(eps)
                    merged = True
                    break
            if not merged:
                groups.append([sid, eps])
        # 没有选集面板时退回“立即播放”按钮，至少保证电影有正片入口
        if not groups:
            pm = re.search(r'<div class="playbtn">[\s\S]*?href="/video/play/(\d+)-(\d+)-(\d+)\.html"', raw)
            if pm:
                groups.append([pm.group(2), [('正片', (pm.group(1), pm.group(2), pm.group(3)))]])
        out = []
        for i, g in enumerate(groups):
            label = self.PLAY_FROM if i == 0 else '%s%d' % (self.PLAY_FROM, i + 1)
            out.extend(self._segments(label, g[1], vid))
        return out

    def _segments(self, label, eps, vid):
        # 客户端按 2048B 截断，长剧必须拆段；同名线路加 (1)(2)，否则壳端互相覆盖
        chunks, cur, size = [], [], 0
        for n, (v, sid, eid) in eps:
            seg = '%s$%s-%s-%s' % (n, vid, sid, eid)
            b = len(seg.encode('utf-8')) + 1
            if cur and size + b > self.SEG:
                chunks.append(cur)
                cur, size = [], 0
            cur.append((n, sid, eid))
            size += b
        if cur:
            chunks.append(cur)
        if len(chunks) <= 1:
            return [(label, self._join(chunks[0] if chunks else [], vid))]
        return [('%s(%d)' % (label, i + 1), self._join(c, vid)) for i, c in enumerate(chunks)]

    def _join(self, eps, vid):
        # vod_play_url 语法：集名$播放id#集名$播放id；播放 id 存三段数字，换域后不用改历史
        return '#'.join('%s$%s-%s-%s' % (n, vid, sid, eid) for n, sid, eid in eps)

    # ================================================================= 播放
    def _play_from_text(self, text, page_url):
        # 播放页唯一可信字段：var cms_player = {...}; 这是服务端写出的真实媒体地址。
        # 外部 d.darvghqyq.site 脚本只做广告弹层，不执行、不解析、不当资源。
        data = self._cms_player(text)
        if not data:
            return {'parse': 1, 'jx': 1, 'url': '', 'playUrl': '', 'header': ''}
        url = self._media_url(data.get('url'))
        if not url:
            return {'parse': 1, 'jx': 1, 'url': '', 'playUrl': '', 'header': ''}
        res = self._play_result(url, page_url)
        # cms_player 的 name 是站点内部播放器名，只做诊断；线路名仍用 PLAY_FROM
        if res.get('parse') == 1 and data.get('jiexi'):
            res['url'] = url
        return res

    def _cms_player(self, text):
        # 先整页解 HTML 实体，再取 var cms_player 到分号；json.loads 处理 \/ 转义
        raw = html_lib.unescape(str(text or ''))
        m = re.search(r'var\s+cms_player\s*=\s*(\{[\s\S]*?\})\s*;', raw)
        body = m.group(1) if m else ''
        if not body:
            i = raw.find('var cms_player')
            if i < 0:
                return {}
            l = raw.find('{', i)
            r = raw.find('};', l)
            if l >= 0 and r > l:
                body = raw[l:r + 1]
        if not body:
            return {}
        try:
            data = json.loads(body)
        except Exception:
            # 个别页面会有尾逗号或未转义引号，退到只抓 url/name 两个字段
            um = re.search(r'"url"\s*:\s*"([^"]+)"', body)
            nm = re.search(r'"name"\s*:\s*"([^"]+)"', body)
            return {'url': um.group(1) if um else '', 'name': nm.group(1) if nm else ''}
        return data if isinstance(data, dict) else {}

    def _media_url(self, url):
        # 媒体地址规范化：解 \/、补协议、过滤广告/播放器/页面地址；广告域名一律不返回
        u = html_lib.unescape(str(url or '')).replace('\\/', '/').strip()
        if u.startswith('//'):
            u = 'https:' + u
        if not u.startswith('http'):
            return ''
        host = (urlparse(u).hostname or '').lower()
        if any(x in host for x in self.AD_HOSTS):
            return ''
        if re.search(r'\.(html?|js|css)(?:[?#]|$)', u, re.I):
            return ''
        return u

    def _play_result(self, url, page_url=''):
        # parse:0 只在实测拿到真媒体后返回；Range 读前 2KB 验 #EXTM3U / ftyp
        if self._probe(url):
            return {'parse': 0, 'jx': 0, 'url': url, 'playUrl': '',
                    'header': json.dumps(self._media_headers(url))}
        # 探活失败的 m3u8 仍交给壳端解析，但不冒充 parse:0；空地址才彻底拒绝
        return {'parse': 1, 'jx': 1, 'url': url, 'playUrl': '',
                'header': json.dumps(self._media_headers(url))}

    def _media_headers(self, url):
        # 媒体 CDN 只给 UA，不带站点 Referer：避免把 malaitv 的 Referer 打到第三方 CDN 被 403
        return {'User-Agent': self.UA}

    def _probe(self, url):
        # 媒体验真：Range 只读前 2KB；同域 120s 内验过直接信任，死域冷却 60s
        host = re.sub(r'^https?://', '', str(url or '')).split('/')[0]
        exp = type(self)._MED.get(host)
        if exp and time.time() < exp:
            return False
        hit = type(self)._TRUST.get(host)
        if hit and time.time() - hit < 120:
            return True
        code, ctype, head = self._head(url)
        if code not in (200, 206) or not head:
            type(self)._MED[host] = time.time() + 60
            return False
        low = (ctype or '').lower()
        ok = (b'#EXTM3U' in head or b'ftyp' in head[:64]
              or 'mpegurl' in low or 'video/' in low)
        if ok:
            type(self)._TRUST[host] = time.time()
            type(self)._MED.pop(host, None)
        return ok

    def _head(self, url, n=2048):
        # 流式读前 n 字节；Referer 传 None 让 requests 删掉 session 里的站点 Referer
        try:
            r = self.session.get(url, headers={'Range': 'bytes=0-%d' % (n - 1), 'Referer': None,
                                               'User-Agent': self.UA},
                                 timeout=(2, 2.5), verify=False, stream=True,
                                 proxies=self.session.proxies or None)
            buf = b''
            try:
                for ch in r.iter_content(1024):
                    buf += ch
                    if len(buf) >= n:
                        break
            finally:
                r.close()
            return r.status_code, r.headers.get('Content-Type') or '', buf
        except Exception:
            return 0, '', b''

    def _req(self, url):
        # 图片代理要完整字节，所以不设 Range；同样删掉站点 Referer
        try:
            r = self.session.get(url, headers={'Referer': None, 'User-Agent': self.UA},
                                 timeout=20, verify=False,
                                 proxies=self.session.proxies or None)
            data = r.content
            code = r.status_code
            ctype = r.headers.get('Content-Type') or ''
            r.close()
            return code, ctype, data
        except Exception:
            return 0, '', b''

    # ================================================================= 工具
    def _pg(self, pg):
        # 页码规范化：壳端可能传 '1' / 1 / '' / 'abc'
        try:
            page = int(str(pg).strip())
        except Exception:
            page = 1
        return page if page > 0 else 1

    def _vid(self, key):
        # 详情 id 规范：支持纯数字、列表第一项、带 /video/ 前缀的 URL
        s = str(key or '').strip()
        m = re.search(r'/video/(\d+)\.html', s)
        if m:
            return m.group(1)
        m = re.search(r'(\d{3,})', s)
        return m.group(1) if m else ''

    def _txt(self, s):
        # 标题/简介里带 HTML 片段和实体，壳端只认纯文本
        s = str(s or '')
        s = re.sub(r'<[^>]+>', '', s)
        s = html_lib.unescape(s).replace('\xa0', ' ')
        s = re.sub(r'\s+', ' ', s)
        return s.strip()

    def _pic(self, p):
        # 封面是 /Pics/vod/... 相对路径，直接拼当前域；已是绝对地址就原样保留
        p = str(p or '').strip()
        if not p:
            return ''
        if p.startswith('//'):
            return 'https:' + p
        return urljoin(self.base.rstrip('/') + '/', p)

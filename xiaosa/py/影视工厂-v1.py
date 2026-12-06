# 影视工厂 TVBox Python 源 v1
# 站点：https://www.iysgc.cc/ 入口 -> iysgc.tv 固定入口页 -> 实际内容站 iysgc1.com
# 路线：MacCMS 内核 + shoutu46 自研主题，详情 /voddetail/{id}.html，播放 /vodplay/{id}-{sid}-{nid}.html
# 日期：2026-12-04；依赖：requests；入口域名不是内容域，源码固定使用 iysgc1.com
# 接口：homeContent / homeVideoContent / categoryContent / detailContent / searchContent / playerContent
# vod_id 协议：详情页纯数字 id；播放 id 为 /vodplay/... 路径，也兼容“集名$路径”
# 已知限制：分类页单页约 48 条且站方无真分页，源内按 24 条本地切片；搜索站方每页 10 条，走真实页码
# 广告规避：只认 /voddetail/ 卡片和 player_aaaa；跳过 ec-ad 广告槽、/ad/f.html 福利社入口和广告 m3u8

import html
import json
import re
import time
from urllib.parse import quote

import requests
from base.spider import Spider


class Spider(Spider):
    HOST = 'https://www.iysgc1.com'
    # 备域已过首页+详情指纹，和主域同模板；只在主域失败时切换
    BACKUP = 'https://iysgc1.com'
    # 分类站方单页约 48 条，24 条一段共两页；搜索站方固定 10 条一页
    LIMIT = 24
    SEARCH_LIMIT = 10
    # 页面缓存 300 秒，请求失败冷却 30 秒，直链只缓存 10 秒避免签名过期
    TTL = 300
    FAIL_TTL = 30
    PLAY_TTL = 10
    # 实测导航的五个频道；首页导航解析失败时用这份兜底
    CATS = (('1', '电影'), ('2', '电视剧'), ('3', '综艺'), ('4', '动漫'), ('5', '短剧'))
    MOBILE_UA = ('Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 '
                 '(KHTML, like Gecko) Chrome/129.0.0.0 Mobile Safari/537.36')
    _CACHE = {}
    _FAIL = {}
    _CAT = {}
    _PLAY = {}
    # 搜索词的总数/总页数缓存：结果少于 10 条时站方不输出页脚，后续空页要复用第 1 页的值
    _SEARCH_META = {}

    # 初始化：绑定主域/备域、会话和类级缓存；缓存只能 setdefault，不能每实例重置
    def init(self, extend=''):
        self.host = self.HOST
        cfg = str(extend or '').strip()
        # extend 支持 JSON 里的 host 或直接 http 地址；不传时用固定内容域
        if cfg.startswith('{'):
            try:
                obj = json.loads(cfg)
                self.host = str(obj.get('host') or self.host).rstrip('/')
            except Exception:
                self.host = self.HOST
        elif cfg.startswith('http'):
            self.host = cfg.rstrip('/')
        self.base = self.host
        self.backup = self.BACKUP if self.host in (self.HOST, self.BACKUP) else ''
        self.headers = {
            'User-Agent': ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                           '(KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36'),
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': self.base + '/',
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.session.trust_env = False
        self._CACHE = type(self)._CACHE.setdefault(self.base, {})
        self._FAIL = type(self)._FAIL.setdefault(self.base, {})
        self._CAT = type(self)._CAT.setdefault(self.base, {})
        self._PLAY = type(self)._PLAY.setdefault(self.base, {})
        self._SEARCH_META = type(self)._SEARCH_META.setdefault(self.base, {})
        return None

    # 源名称：壳端展示用，固定站点中文名
    def getName(self):
        return '影视工厂'

    # 首页接口：分类来自 /vodtype/{id}.html；列表只取 /voddetail/ 卡片，广告槽不进入列表
    def homeContent(self, filter):
        text = self._html(self.base + '/')
        return {'class': self._classes(text), 'list': self._list(text)}

    # 首页视频接口：与首页共用解析，壳端不调用时也返回同一份兼容数据
    def homeVideoContent(self):
        text = self._html(self.base + '/')
        return {'list': self._list(text)}

    # 分类接口：站方分类页只有第一页，源内把单页 48 条按 24 条切片，pagecount 由总条数算出
    def categoryContent(self, tid, pg, filter, extend):
        page = self._pg(pg)
        key = re.sub(r'[^0-9]', '', str(tid or ''))
        if not key:
            return {'page': page, 'pagecount': 1, 'limit': self.LIMIT, 'total': 0, 'list': []}
        all_vods = self._category_all(key)
        total = len(all_vods)
        pagecount = (total + self.LIMIT - 1) // self.LIMIT
        if pagecount < 1:
            pagecount = 1
        start = (page - 1) * self.LIMIT
        vods = all_vods[start:start + self.LIMIT] if page <= pagecount else []
        return {'page': page, 'pagecount': pagecount, 'limit': self.LIMIT,
                'total': total, 'list': vods}

    # 搜索接口：真实请求 MacCMS /vodsearch/ 路由；第 1 页 13 个短横，第 N 页 10 个短横+页码+3 个短横
    def searchContent(self, key, quick, pg='1'):
        page = self._pg(pg)
        word = str(key or '').strip()
        if not word:
            return {'page': page, 'pagecount': 1, 'limit': self.SEARCH_LIMIT, 'total': 0, 'list': []}
        q = quote(word, safe='')
        if page == 1:
            url = '%s/vodsearch/%s-------------.html' % (self.base, q)
        else:
            url = '%s/vodsearch/%s----------%d---.html' % (self.base, q, page)
        text = self._html(url)
        vods = self._search_list(text)
        # 优先读页脚“共44条数据,当前1/5页”；结果不足 10 条时页脚缺失，用缓存或实际条数兜底
        total, _cur, real_pc = self._pageinfo(text)
        meta = self._SEARCH_META.get(word)
        if real_pc > 0:
            pagecount = real_pc
            self._SEARCH_META[word] = (time.time(), total, pagecount)
        elif not vods and meta:
            total, pagecount = meta[1], meta[2]
        elif page > 1 and not vods:
            pagecount = page - 1
        elif len(vods) >= self.SEARCH_LIMIT:
            pagecount = page + 1
        else:
            pagecount = page
        if pagecount < 1:
            pagecount = 1
        if total <= 0:
            total = (pagecount - 1) * self.SEARCH_LIMIT + len(vods)
            self._SEARCH_META[word] = (time.time(), total, pagecount)
        return {'page': page, 'pagecount': pagecount, 'limit': self.SEARCH_LIMIT,
                'total': total, 'list': vods}

    # 详情接口：兼容 list 和裸字符串 id；线路按 tab 的 badge 数量对齐选集块，避免 sid 顺序错位
    def detailContent(self, ids):
        if isinstance(ids, (list, tuple)):
            ids = ids[0] if ids else ''
        key = str(ids or '').strip()
        m = re.search(r'(\d+)', key)
        if not m:
            return {'list': []}
        vid = m.group(1)
        text = self._html('%s/voddetail/%s.html' % (self.base, vid))
        if not text:
            return {'list': []}
        vod = self._vod(text, vid)
        lines = self._lines(text, vid)
        parts = []
        for label, urls in lines:
            parts.extend(self._segments(label, urls))
        if not parts:
            return {'list': [vod]}
        vod['vod_play_from'] = '$$$'.join(x[0] for x in parts)
        vod['vod_play_url'] = '$$$'.join(x[1] for x in parts)
        return {'list': [vod]}

    # 播放接口：只从播放页 player_aaaa 取地址；没有 JSON 就回落播放页，绝不抓页面里的广告 m3u8
    def playerContent(self, flag, id, vipFlags):
        raw = str(id or '').strip()
        if '$' in raw:
            raw = raw.rsplit('$', 1)[1]
        if '|' in raw:
            raw = raw.split('|', 1)[0]
        if not raw:
            return {'parse': 1, 'jx': 0, 'url': '', 'playUrl': '', 'header': json.dumps(self.headers)}
        page_url = raw if raw.startswith('http') else self.base + '/' + raw.lstrip('/')
        now = time.time()
        hit = self._PLAY.get(raw)
        direct = hit[1] if hit and now - hit[0] < self.PLAY_TTL else ''
        if not direct:
            text = self._html(page_url)
            info = self._player_info(text)
            media = str(info.get('url') or '')
            encrypt = int(info.get('encrypt') or 0)
            if media and encrypt == 0 and self._probe(media):
                direct = media
                self._PLAY[raw] = (now, direct, page_url)
        if direct:
            return {'parse': 0, 'jx': 0, 'url': direct, 'playUrl': '',
                    'header': json.dumps(self.headers)}
        return {'parse': 1, 'jx': 0, 'url': page_url, 'playUrl': '',
                'header': json.dumps(self.headers)}

    # 域名池：主域与备域均实测同标题、同 shoutu46 模板、同详情路由；入口站不冒充内容域
    def _cands(self):
        return [self.HOST, self.BACKUP]

    # 分类导航：优先读首页导航，数量不足时回落到实测的五个频道
    def _classes(self, text):
        rows = re.findall(r'href="/vodtype/(\d+)\.html"[^>]*>(.*?)</a>', text or '', re.S)
        out, seen = [], set()
        for tid, raw in rows:
            name = self._clean(raw)
            if not name or tid in seen:
                continue
            seen.add(tid)
            out.append({'type_id': tid, 'type_name': name})
        if len(out) < len(self.CATS):
            out = [{'type_id': tid, 'type_name': name} for tid, name in self.CATS]
        return out

    # 分类全量：站方分类页只给一页，缓存整页后按 LIMIT 本地切片；不伪造远端页码
    def _category_all(self, tid):
        hit = self._CAT.get(tid)
        if hit and time.time() - hit[0] < self.TTL:
            return hit[1]
        text = self._html('%s/vodtype/%s.html' % (self.base, tid))
        vods = self._list(text, search=False)
        if len(self._CAT) > 20:
            self._CAT.clear()
        self._CAT[tid] = (time.time(), vods)
        return vods

    # 普通列表卡片：按 public-list-box 切块，跳过块首页头，按详情 id 去重
    def _list(self, text, search=False):
        if search:
            blocks = re.split(r'<div class="public-list-box search-box', str(text or ''))
        else:
            blocks = re.split(r'<div class="public-list-box', str(text or ''))
        blocks = blocks[1:]
        out, seen = [], set()
        for block in blocks:
            # 广告槽和福利社入口没有详情 id，这里再显式挡一次，避免以后主题插入广告卡
            if 'ec-ad' in block[:600] or 'href="/ad/' in block[:600]:
                continue
            m = re.search(r'/voddetail/(\d+)\.html', block)
            if not m:
                continue
            vid = m.group(1)
            if vid in seen:
                continue
            seen.add(vid)
            name = self._card_name(block, search)
            pic = self._card_pic(block)
            remarks = ''
            rm = re.search(r'<span[^>]*class="[^"]*public-list-prb[^"]*"[^>]*>(.*?)</span>',
                           block, re.S)
            if rm:
                remarks = self._clean(rm.group(1))
            if not name and not pic:
                continue
            out.append({'vod_id': vid, 'vod_name': name or ('影片%s' % vid),
                        'vod_pic': pic, 'vod_remarks': remarks})
        return out

    # 搜索卡片单独走 search-box 前缀，避免把页头推荐位的 title 误当第一条搜索结果
    # 这一步不扫全页 detail 链接，否则推荐位会把搜索结果条数撑大
    def _search_list(self, text):
        return self._list(text, search=True)

    # 卡片标题顺序：a 的 title 属性、thumb-txt、time-title、封面 alt；搜索页通常只有 thumb-txt
    def _card_name(self, block, search):
        pats = []
        if search:
            pats.append(r'<div[^>]*class="[^"]*thumb-txt[^"]*"[^>]*>(.*?)</div>')
        pats.extend([
            r'<a[^>]+title="([^"]+)"',
            r'<div[^>]*class="[^"]*time-title[^"]*"[^>]*>(.*?)</div>',
            r'<img[^>]+alt="([^"]+)"',
        ])
        for p in pats:
            m = re.search(p, block, re.S)
            if m:
                name = self._clean(m.group(1))
                name = re.sub(r'封面图$', '', name).strip()
                if name:
                    return name
        return ''

    # 卡片封面只认卡片自己的 data-src/src；占位图 img-bj-k-1.webp 不返回
    def _card_pic(self, block):
        m = re.search(r'<img[^>]+(?:data-src|src)="([^"]+)"', block, re.S)
        if not m:
            return ''
        pic = m.group(1).strip()
        if 'img-bj-k-1.webp' in pic:
            return ''
        return self._pic(pic)

    # 详情元信息：h3 隐藏标题、detail-pic 封面、参数 ul 的年份/地区/主演/导演/简介
    def _vod(self, text, vid):
        name = self._field(text, r'<h3[^>]*class="[^"]*slide-info-title[^"]*"[^>]*>(.*?)</h3>')
        if not name:
            name = self._field(text, r'<h1[^>]*>(.*?)</h1>')
        if not name:
            m = re.search(r'<title>(.*?)</title>', text, re.S)
            name = self._clean(m.group(1)).split(' - ')[0].split('_')[0] if m else ''
        pic = ''
        pm = re.search(r'<div[^>]*class="[^"]*detail-pic[^"]*"[^>]*>(.*?)</div>', text, re.S)
        if pm:
            im = re.search(r'<img[^>]+(?:data-src|src)="([^"]+)"', pm.group(1), re.S)
            if im:
                pic = self._pic(im.group(1))
        if not pic:
            im = re.search(r'<img[^>]+data-src="([^"]*upload/vod/[^"]+)"', text, re.S)
            if im:
                pic = self._pic(im.group(1))
        remarks = self._field(text, r'<span[^>]*class="[^"]*slide-info-remarks[^"]*"[^>]*>(.*?)</span>')
        year = self._field(text, r'年份[：:]\s*(?:</?[^>]+>)*([0-9]{4})')
        area = self._field(text, r'地区[：:]\s*(?:</?[^>]+>)*([^<\s]{1,12})')
        actor = self._field(text, r'主演[：:](.*?)</li>')
        director = self._field(text, r'导演[：:](.*?)</li>')
        content = self._field(text, r'简介[：:](.*?)</li>')
        lang = self._field(text, r'语言[：:](.*?)</li>')
        pubdate = self._field(text, r'更新[：:](.*?)</li>')
        return {'vod_id': vid, 'vod_name': name, 'vod_pic': pic,
                'vod_remarks': remarks, 'vod_year': year, 'vod_area': area,
                'vod_actor': actor, 'vod_director': director, 'vod_content': content,
                'vod_lang': lang, 'vod_pubdate': pubdate}

    # 线路：tab 名称按 badge 过滤后与 anthology-list-box 顺序对齐；sid 顺序不参与线路排序
    def _lines(self, text, vid):
        tab_start = text.find('anthology-tab')
        list_start = text.find('anthology-list')
        if list_start < 0:
            return []
        tab_block = text[tab_start:list_start] if tab_start >= 0 else ''
        raw_tabs = re.findall(r'<a[^>]*class="[^"]*swiper-slide[^"]*"[^>]*>(.*?)</a>',
                              tab_block, re.S)
        tabs = []
        badge_tabs = []
        for raw in raw_tabs:
            has_badge = bool(re.search(r'class="[^"]*badge[^"]*"', raw))
            label = self._clean(re.sub(r'<span[^>]*class="[^"]*badge[^"]*"[^>]*>.*?</span>',
                                       '', raw, flags=re.S))
            tabs.append(label)
            if has_badge:
                badge_tabs.append(label)
        boxes = re.split(r'<div class="anthology-list-box', text[list_start:])[1:]
        if not boxes:
            links = re.findall(r'href="([^"]*vodplay/[^"]+)"[^>]*>(.*?)</a>', text, re.S)
            return [('线路1', '#'.join('%s$%s' % (self._ep_name(n, i), h)
                                       for i, (h, n) in enumerate(links)))] if links else []
        # 180492 有 6 个 tab 但只渲染 5 个选集块，http下载没有选集；保留带 badge 的 tab 才对齐
        if len(boxes) < len(tabs) and len(badge_tabs) == len(boxes):
            tabs = badge_tabs
        out = []
        for i, box in enumerate(boxes):
            hrefs = re.findall(r'href="([^"]*vodplay/[^"]+)"[^>]*>(.*?)</a>', box, re.S)
            if not hrefs:
                continue
            label = tabs[i] if i < len(tabs) and tabs[i] else ('线路%d' % (i + 1))
            label = label.replace('$$$', '').replace('$', '＄').strip()
            eps = []
            for j, (href, ep) in enumerate(hrefs):
                eps.append('%s$%s' % (self._ep_name(ep, j), href))
            out.append((label or ('线路%d' % (i + 1)), '#'.join(eps)))
        return out

    # 单条线路超过 1900 字节就切段，段名加 (1)(2)，段间顺序不变；不切会被壳端截断长剧
    def _segments(self, label, urls):
        eps = [x for x in str(urls or '').split('#') if x.strip()]
        chunks, cur, size = [], [], 0
        for ep in eps:
            need = len(ep.encode('utf-8')) + 1
            if cur and size + need > 1900:
                chunks.append(cur)
                cur, size = [], 0
            cur.append(ep)
            size += need
        if cur:
            chunks.append(cur)
        if len(chunks) <= 1:
            return [(label, urls)] if urls else []
        return [('%s(%d)' % (label, i + 1), '#'.join(c)) for i, c in enumerate(chunks)]

    # 播放配置解析：player_aaaa 是唯一可信来源，json 里的 url 才是正片，页面广告位不参与
    def _player_info(self, text):
        m = re.search(r'player_aaaa\s*=\s*\{', str(text or ''))
        if not m:
            return {}
        raw = self._brace(text, text.find('{', m.end() - 1))
        if not raw:
            return {}
        try:
            info = json.loads(raw)
        except Exception:
            return {}
        u = str(info.get('url') or '').replace('\\/', '/').strip()
        if u.startswith('//'):
            u = 'https:' + u
        info['url'] = u
        return info

    # 括号配平：播放 JSON 里有中文、转义斜杠和嵌套对象，正则截取会断，必须按引号状态配平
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

    # 直链验真：只读 2KB，必须命中 #EXTM3U 或 ftyp；只有 200 状态不算可播
    def _probe(self, url):
        try:
            h = dict(self.headers)
            h['Range'] = 'bytes=0-2047'
            h['Referer'] = self.base + '/'
            r = self.session.get(url, headers=h, timeout=(5, 12),
                                 allow_redirects=True, proxies=self.session.proxies or None,
                                 verify=True)
            if r.status_code not in (200, 206) or not r.content:
                return False
            data = r.content[:4096]
            ctype = str(r.headers.get('Content-Type') or '').lower()
            if url.lower().split('?')[0].endswith('.m3u8'):
                # HLS 必须看到播放列表头；只看 200 会把广告 HTML 当正片
                return data.startswith(b'#EXTM3U')
            return data.startswith(b'#EXTM3U') or b'ftyp' in data[:32] or ctype.startswith('video/')
        except Exception:
            return False

    # HTML 获取：显式 UTF-8 解码；requests 会把无 charset 的响应猜成 ISO-8859-1，直接 r.text 会乱码
    def _html(self, url):
        text = self._fetch(url)
        if text:
            return text
        if self.backup and self.base != self.backup:
            alt = url.replace(self.base, self.backup, 1)
            text = self._fetch(alt)
            if text:
                self.base = self.backup
                self.headers['Referer'] = self.base + '/'
                return text
        return ''

    # 网络层：复用 session、失败冷却、403/429 换移动 UA 重试一次；只做 8 次以内的常规请求
    def _fetch(self, url):
        hit = self._CACHE.get(url)
        if hit and time.time() - hit[0] < self.TTL:
            return hit[1]
        fail = self._FAIL.get(url)
        if fail and time.time() - fail < self.FAIL_TTL:
            return ''
        text = ''
        for attempt in range(2):
            h = dict(self.headers)
            h['Referer'] = self.base + '/'
            if attempt:
                h['User-Agent'] = self.MOBILE_UA
            try:
                r = self.session.get(url, headers=h, timeout=(6, 18), allow_redirects=True,
                                     proxies=self.session.proxies or None, verify=True)
                if r.status_code in (403, 429) and attempt == 0:
                    time.sleep(1)
                    continue
                if r.status_code == 200 and r.content:
                    data = r.content
                    if data[:2] == b'\x1f\x8b':
                        import gzip
                        data = gzip.decompress(data)
                    try:
                        text = data.decode('utf-8')
                    except Exception:
                        try:
                            text = data.decode('gb18030')
                        except Exception:
                            text = data.decode('utf-8', 'ignore')
                break
            except Exception:
                break
        if not text:
            self._FAIL[url] = time.time()
            return ''
        if len(self._CACHE) > 200:
            self._CACHE.clear()
        self._CACHE[url] = (time.time(), text)
        return text

    # 搜索页脚带真实总数和总页数：“共44条数据,当前1/5页”；category 页没有这段
    def _pageinfo(self, text):
        m = re.search(r'共\s*(\d+)\s*条数据[，,]\s*当前\s*(\d+)\s*/\s*(\d+)\s*页', str(text or ''), re.S)
        if m:
            return int(m.group(1)), int(m.group(2)), int(m.group(3))
        return 0, 0, 0

    # 标签/属性清理：去标签、还原实体、压缩空白；用于线路名和卡片名
    def _clean(self, value):
        s = re.sub(r'<[^>]+>', '', str(value or ''))
        s = html.unescape(s).replace('\u00a0', ' ')
        # 站方标题里夹了零宽空格，不清理会让同一个片名看起来像两条
        s = s.replace('\u200b', '').replace('\u200e', '').replace('\u200f', '').replace('\ufeff', '')
        return re.sub(r'\s+', ' ', s).strip()

    # 字段抽取：捕获组去标签后返回；没有命中返回空串
    def _field(self, text, pattern):
        m = re.search(pattern, str(text or ''), re.S)
        return self._clean(m.group(1)) if m else ''

    # 集名：优先页面给的“第01集/日期特辑”，空名补第N集，避免线路里出现裸 $ 分隔
    def _ep_name(self, raw, index):
        name = self._clean(raw)
        if not name:
            name = '第%02d集' % (index + 1)
        return name.replace('$', '＄').replace('#', '＃').strip()

    # 封面地址：协议相对补 https，http 升级 https，站内相对补主域
    def _pic(self, pic):
        s = str(pic or '').strip()
        if s.startswith('//'):
            return 'https:' + s
        if s.startswith('http://'):
            return 'https://' + s[7:]
        if s.startswith('/'):
            return self.host + s
        return s

    # 页码归一化：字符串、0、负数都落到 1，保证契约回传 page 与请求一致
    def _pg(self, pg):
        try:
            page = int(pg)
        except Exception:
            page = 1
        return page if page > 0 else 1

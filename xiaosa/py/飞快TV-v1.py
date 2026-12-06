# 飞快TV TVBox Python 源 v1
# 站点：https://feikuai.in/（首页 title：飞快TV - 免费高清影视在线播放网盘下载）
# 路线：MacCMS + mxtheme；详情 /voddetail/{id}.html，分类库 /vodshow/{tid}-----------.html
# 日期：2026-12-04；依赖：requests；入口页/发布页只做域名参考，内容统一走 vodshow/voddetail
# 接口：homeContent / homeVideoContent / categoryContent / detailContent / searchContent / playerContent
# vod_id 协议：详情页纯数字 id；播放 id 为“集名$直链”，兜底为 /vodplay/... 路径
# 已知限制：分类每页 40 条、尾页 1940 页；搜索每页 16 条，精确片名可能只有 1 条
# 广告规避：只解析结果容器和 fk-online-download-data；跳过 fk-adwall、广告卡片和非 m3u8 跳转
# 域池：feikuai.in 主域，feikuai.cc / feikuai.tv / www.feikuai.in 已过同标题+详情指纹

import html
import json
import re
import time
from urllib.parse import quote

import requests
from base.spider import Spider


class Spider(Spider):
    HOST = 'https://feikuai.in'
    BACKUP = 'https://feikuai.cc'
    # 镜像站与主域同模板、同详情路由；只在主域请求失败时尝试
    MIRRORS = ('https://feikuai.tv', 'https://www.feikuai.in')
    # 分类每页 40 条，搜索每页 16 条；数值来自实际页面容器
    LIMIT = 40
    SEARCH_LIMIT = 16
    # 页面缓存 300 秒、失败冷却 30 秒、播放地址只缓存 10 秒
    TTL = 300
    FAIL_TTL = 30
    PLAY_TTL = 10
    # 实测导航四个频道；分类 5 是系统提示页，不能硬塞进导航
    CATS = (('1', '电影'), ('2', '剧集'), ('3', '综艺'), ('4', '动漫'))
    # 这些资源线路实测可直连；ffm3u8 在当前网络会重置，排在最后但仍保留
    GOOD_FROM = ('rym3u8', 'bfzym3u8', '1080zyk', 'dyttm3u8', 'wsym3u8')
    MOBILE_UA = ('Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 '
                 '(KHTML, like Gecko) Chrome/129.0.0.0 Mobile Safari/537.36')
    _CACHE = {}
    _FAIL = {}
    _PLAY = {}

    # 初始化：绑定主域/镜像、会话和缓存；缓存 setdefault 绑定类属性，不随实例重置
    def init(self, extend=''):
        self.host = self.HOST
        cfg = str(extend or '').strip()
        # extend 允许 JSON host 或直接 http 地址；没有配置时固定主域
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
        self._PLAY = type(self)._PLAY.setdefault(self.base, {})
        return None

    # 源名称：壳端展示用，使用站点中文名
    def getName(self):
        return '飞快TV'

    # 首页接口：只取 module-poster-item 内容卡，广告墙 fk-adwall 不参与列表
    def homeContent(self, filter):
        text = self._html(self.base + '/')
        return {'class': self._classes(text), 'list': self._poster_list(text)}

    # 首页视频接口：与 homeContent 共用卡片解析，兼容只拉视频列表的壳端
    def homeVideoContent(self):
        text = self._html(self.base + '/')
        return {'list': self._poster_list(text)}

    # 分类接口：真实远端分页 /vodshow/{tid}--------{pg}---.html，pagecount 从“尾页”链接读取
    def categoryContent(self, tid, pg, filter, extend):
        page = self._pg(pg)
        key = re.sub(r'[^0-9]', '', str(tid or ''))
        if not key:
            return {'page': page, 'pagecount': 1, 'limit': self.LIMIT, 'total': 0, 'list': []}
        if page == 1:
            url = '%s/vodshow/%s-----------.html' % (self.base, key)
        else:
            url = '%s/vodshow/%s--------%d---.html' % (self.base, key, page)
        text = self._html(url)
        vods = self._poster_list(text, container=True)
        pagecount = self._pagecount(text)
        if pagecount < 1:
            pagecount = page + 1 if len(vods) >= self.LIMIT else page
        total = pagecount * self.LIMIT
        return {'page': page, 'pagecount': pagecount, 'limit': self.LIMIT,
                'total': total, 'list': vods if page <= pagecount else []}

    # 搜索接口：真实请求 /vodsearch/；p1 十三个短横，pN 十个短横+页码+三个短横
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
        total, pagecount = self._search_meta(text)
        if pagecount < 1:
            pagecount = page + 1 if len(vods) >= self.SEARCH_LIMIT else page
        if total < 1:
            total = (pagecount - 1) * self.SEARCH_LIMIT + len(vods)
        return {'page': page, 'pagecount': pagecount, 'limit': self.SEARCH_LIMIT,
                'total': total, 'list': vods}

    # 详情接口：优先 fk-online-download-data 的直链，缺 JSON 时退到 module-play-list 链接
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
        parts = self._source_parts(text)
        if not parts:
            parts = self._fallback_parts(text)
        if not parts:
            return {'list': [vod]}
        vod['vod_play_from'] = '$$$'.join(x[0] for x in parts)
        vod['vod_play_url'] = '$$$'.join(x[1] for x in parts)
        return {'list': [vod]}

    # 播放接口：直链优先，只有相对 /vodplay/ 才回源；禁止拿页面广告 m3u8 当正片
    def playerContent(self, flag, id, vipFlags):
        raw = str(id or '').strip()
        if '$' in raw:
            raw = raw.rsplit('$', 1)[1]
        if '|' in raw:
            raw = raw.split('|', 1)[0]
        if not raw:
            return {'parse': 1, 'jx': 0, 'url': '', 'playUrl': '', 'header': json.dumps(self.headers)}
        media = self._media(raw)
        if media:
            now = time.time()
            hit = self._PLAY.get(raw)
            direct = hit[1] if hit and now - hit[0] < self.PLAY_TTL else ''
            if not direct and self._probe(media):
                direct = media
                self._PLAY[raw] = (now, direct)
            # 直链来自 fk-online-download-data，探活失败也原样给壳端试；绝不把 m3u8 当解析页
            return {'parse': 0, 'jx': 0, 'url': direct or media, 'playUrl': '',
                    'header': json.dumps(self.headers)}
        page_url = raw if raw.startswith('http') else self.base + '/' + raw.lstrip('/')
        text = self._html(page_url)
        info = self._player_info(text)
        u = self._media(str(info.get('url') or ''))
        if u and self._probe(u):
            return {'parse': 0, 'jx': 0, 'url': u, 'playUrl': '',
                    'header': json.dumps(self.headers)}
        return {'parse': 1, 'jx': 0, 'url': page_url, 'playUrl': '',
                'header': json.dumps(self.headers)}

    # 域池：主域+备域+两个镜像；feikuai.com/vip 实测连不通，不放进候选
    # 只在主域请求失败时逐个换域，每个域最多两次请求，避免整页卡死
    def _cands(self):
        return [self.HOST, self.BACKUP] + list(self.MIRRORS)

    # 分类导航：解析 /vodtype/ 链接；不足四个时用实测频道兜底
    def _classes(self, text):
        rows = re.findall(r'href="/vodtype/(\d+)\.html"[^>]*aria-label="([^"]+)"',
                          text or '', re.S)
        out, seen = [], set()
        for tid, name in rows:
            name = self._clean(name)
            if not name or tid in seen:
                continue
            seen.add(tid)
            out.append({'type_id': tid, 'type_name': name})
        if len(out) < len(self.CATS):
            out = [{'type_id': tid, 'type_name': name} for tid, name in self.CATS]
        return out

    # 首页/分类海报卡：切片后按 module-poster-item 解析，按详情 id 去重
    def _poster_list(self, text, container=False):
        body = str(text or '')
        if container:
            start = body.find('module-items module-poster-items-base')
            if start >= 0:
                end = body.find('page-link', start)
                body = body[start:end] if end >= 0 else body[start:]
        pat = r'<a[^>]*href="/voddetail/(\d+)\.html"[^>]*class="[^"]*module-poster-item[^"]*"[^>]*>(.*?)</a>'
        out, seen = [], set()
        for m in re.finditer(pat, body, re.S):
            vid = m.group(1)
            if vid in seen:
                continue
            block = m.group(0)
            name = self._attr(block, 'title') or self._field(block, r'<div[^>]*class="[^"]*module-poster-item-title[^"]*"[^>]*>(.*?)</div>')
            pic = self._pic(self._first_attr(block, ('data-original', 'data-local', 'data-remote')))
            note = self._field(block, r'<div[^>]*class="[^"]*module-item-note[^"]*"[^>]*>(.*?)</div>')
            if not name and not pic:
                continue
            seen.add(vid)
            out.append({'vod_id': vid, 'vod_name': name or ('影片%s' % vid),
                        'vod_pic': pic, 'vod_remarks': note})
        return out

    # 搜索结果卡：只切片 id=resultList 到 resultPaging，避免把推荐位和广告位算进结果
    def _search_list(self, text):
        body = str(text or '')
        start = body.find('id="resultList"')
        end = body.find('id="resultPaging"', start)
        if start >= 0:
            body = body[start:end] if end >= 0 else body[start:]
        blocks = re.split(r'<div class="module-card-item module-item">', body)[1:]
        out, seen = [], set()
        for block in blocks:
            m = re.search(r'/voddetail/(\d+)\.html', block)
            if not m:
                continue
            vid = m.group(1)
            if vid in seen:
                continue
            name = self._field(block, r'<div[^>]*class="[^"]*module-card-item-title[^"]*"[^>]*>(.*?)</div>')
            if not name:
                name = self._attr(block, 'alt')
            pic = self._pic(self._first_attr(block, ('data-original', 'data-local', 'data-remote')))
            note = self._field(block, r'<div[^>]*class="[^"]*module-item-note[^"]*"[^>]*>(.*?)</div>')
            seen.add(vid)
            out.append({'vod_id': vid, 'vod_name': name or ('影片%s' % vid),
                        'vod_pic': pic, 'vod_remarks': note})
        return out

    # 详情元信息：优先 JSON-LD，字段缺失再读 module-info 参数行；封面统一 https
    def _vod(self, text, vid):
        data = self._ld(text)
        name = self._clean(data.get('name')) if data else ''
        if not name:
            name = self._field(text, r'<div[^>]*class="[^"]*module-info-tag[^"]*"[^>]*>\s*<div[^>]*class="[^"]*module-info-tag-link[^"]*"[^>]*>\s*<span>(.*?)</span>')
        if not name:
            m = re.search(r'<title>(.*?)</title>', text, re.S)
            name = self._clean(m.group(1)).split(' ')[0] if m else ''
        images = data.get('image') or data.get('thumbnailUrl') or [] if data else []
        if isinstance(images, str):
            images = [images]
        pic = self._pic(images[0]) if images else ''
        if not pic:
            pic = self._pic(self._first_attr(text, ('data-original', 'data-local')))
        remarks = self._field(text, r'<div[^>]*class="[^"]*module-item-note[^"]*"[^>]*>(.*?)</div>')
        year = ''
        date = str(data.get('datePublished') or '') if data else ''
        if date[:4].isdigit():
            year = date[:4]
        actor = ''
        if data and data.get('actor'):
            actor = ','.join(str(x.get('name') or '') for x in data['actor'] if isinstance(x, dict))
        content = self._clean(data.get('description')) if data else ''
        director = self._item_value(text, '导演')
        area = self._area(text)
        lang = self._clean(data.get('inLanguage')) if data else ''
        return {'vod_id': vid, 'vod_name': name, 'vod_pic': pic, 'vod_remarks': remarks,
                'vod_year': year, 'vod_area': area, 'vod_actor': actor,
                'vod_director': director, 'vod_content': content,
                'vod_lang': lang, 'vod_pubdate': date}

    # JSON-LD 解析：详情页常是数组，取第一个 VideoObject；坏 JSON 不抛到接口外
    def _ld(self, text):
        m = re.search(r'<script[^>]+type="application/ld\+json"[^>]*>(.*?)</script>', text, re.S)
        if not m:
            return {}
        try:
            obj = json.loads(m.group(1).strip())
        except Exception:
            return {}
        if isinstance(obj, list):
            for x in obj:
                if isinstance(x, dict) and 'VideoObject' in str(x.get('@type')):
                    return x
            return obj[0] if obj and isinstance(obj[0], dict) else {}
        return obj if isinstance(obj, dict) else {}

    # 参数行：导演/主演等字段在 span + div 里，去掉标签只留名字
    def _item_value(self, text, label):
        m = re.search(r'<span[^>]*class="[^"]*module-info-item-title[^"]*"[^>]*>%s[：:]</span>(.*?)</div>' % label,
                      text, re.S)
        return self._clean(m.group(1)) if m else ''

    # 地区从 module-info-tag 的链接里取；避免把年份误当地区
    def _area(self, text):
        m = re.search(r'<div[^>]*class="[^"]*module-info-tag-link[^"]*"[^>]*>\s*<a[^>]*title="([^"]+)"[^>]*>', text, re.S)
        if m:
            v = self._clean(m.group(1))
            if v and not v.isdigit() and len(v) <= 12:
                return v
        return ''

    # 在线线路：解析 fk-online-download-data 的 sources，按 from 排序，跳过广告源和非直链
    # JSON 内的 episodes 直接给正片地址，不再逐集请求 /vodplay；解析失败才走 fallback
    def _source_parts(self, text):
        data = self._online_data(text)
        if not data:
            return []
        groups = []
        for src in data.get('sources') or []:
            if not isinstance(src, dict):
                continue
            show = self._clean(src.get('show'))
            froms = str(src.get('from') or '')
            if re.search(r'^广告|^AD', show, re.I):
                continue
            eps = []
            for ep in src.get('episodes') or []:
                if not isinstance(ep, dict):
                    continue
                u = self._media(str(ep.get('url') or ''))
                if not u:
                    continue
                name = self._clean(ep.get('name')) or ('第%02d集' % (len(eps) + 1))
                name = name.replace('$', '＄').replace('#', '＃')
                eps.append('%s$%s' % (name, u))
            if not eps:
                continue
            label = show or froms or ('线路%d' % (len(groups) + 1))
            label = label.replace('$$$', '').replace('$', '＄')
            groups.append((self._from_rank(froms), label, '#'.join(eps)))
        groups.sort(key=lambda x: x[0])
        out = []
        used = set()
        for _, label, urls in groups:
            for seg_label, seg_urls in self._segments(label, urls):
                if seg_label in used:
                    seg_label = '%s(%d)' % (seg_label, len(out) + 1)
                used.add(seg_label)
                out.append((seg_label, seg_urls))
        return out

    # 线路优先级：实测 rym3u8/bfzym3u8/1080zyk/dyttm3u8/wsym3u8 可直连，ffm3u8 最后
    def _from_rank(self, value):
        v = str(value or '').lower()
        if v in self.GOOD_FROM:
            return 0
        if 'ffm' in v:
            return 2
        return 1

    # 兜底选集：详情没有 JSON 时只认 /vodplay/ 链接，按 sid 分组，不抓广告 iframe
    def _fallback_parts(self, text):
        links = re.findall(r'href="(/vodplay/\d+-\d+-\d+\.html)"[^>]*>(.*?)</a>', text, re.S)
        if not links:
            return []
        groups, names = {}, []
        seen_href = set()
        for href, raw in links:
            if href in seen_href:
                continue
            seen_href.add(href)
            sid = re.search(r'/vodplay/\d+-(\d+)-', href)
            if not sid:
                continue
            key = sid.group(1)
            if key not in groups:
                groups[key] = []
                names.append('线路%d' % (len(names) + 1))
            ep = self._clean(raw)
            if not ep or ep in ('立即播放', '播放'):
                ep = '第%02d集' % (len(groups[key]) + 1)
            ep = ep.replace('$', '＄').replace('#', '＃')
            groups[key].append('%s$%s' % (ep, href))
        out = []
        for i, key in enumerate(groups):
            urls = '#'.join(groups[key])
            if urls:
                out.extend(self._segments(names[i], urls))
        return out

    # fk-online-download-data：JSON 脚本是整页唯一可信的正片来源，先按 id 精确定位再 loads
    def _online_data(self, text):
        m = re.search(r'id="fk-online-download-data"[^>]*>(.*?)</script>', str(text or ''), re.S)
        if not m:
            return {}
        try:
            return json.loads(m.group(1).strip())
        except Exception:
            return {}

    # 播放页兜底：player_aaaa 能直出媒体才用，否则读同一份 online JSON 的 currentSid/currentNid
    def _player_info(self, text):
        m = re.search(r'player_aaaa\s*=\s*\{', str(text or ''))
        if m:
            raw = self._brace(text, text.find('{', m.end() - 1))
            if raw:
                try:
                    info = json.loads(raw)
                    u = self._media(str(info.get('url') or ''))
                    if u and self._probe(u):
                        info['url'] = u
                        return info
                except Exception:
                    pass
        data = self._online_data(text)
        if data:
            sid = str(data.get('currentSid') or '')
            nid = str(data.get('currentNid') or '')
            cands = []
            # 当前 sid 优先但不迷信它：站方默认 ffm 在本机会重置，按可探测线路顺序找第一条能播的
            for src in sorted(data.get('sources') or [], key=lambda x: self._from_rank(str(x.get('from') or ''))):
                cur = str(src.get('sid') or '') == sid
                for ep in (src.get('episodes') or []):
                    if cur and nid and str(ep.get('nid') or '') != nid:
                        continue
                    u = self._media(str(ep.get('url') or ''))
                    if not u:
                        continue
                    if self._probe(u):
                        return {'url': u}
                    cands.append(u)
            if cands:
                return {'url': cands[0]}
        return {}

    # 括号配平：播放 JSON 含中文和转义斜杠，正则截取会断，按引号状态配平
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

    # 直链归一：只接受 http(s) 的 m3u8/mp4，协议相对补 https，HTML 实体解码
    def _media(self, value):
        u = html.unescape(str(value or '')).strip().replace('\\/', '/')
        if u.startswith('//'):
            u = 'https:' + u
        if not u.startswith('http'):
            return ''
        low = u.lower().split('?')[0]
        if low.endswith('.m3u8') or low.endswith('.mp4'):
            return u
        return ''

    # 分页总数：分类页“尾页”链接最可靠，搜索页则由 data-total 提供
    # 尾页地址形如 /vodshow/1--------1940---.html，取 1940---.html 前的数字而不是第一个 1
    def _pagecount(self, text):
        m = re.search(r'href="([^"]*)"[^>]*title="尾页"', text, re.S)
        if not m:
            m = re.search(r'title="尾页"[^>]*href="([^"]*)"', text, re.S)
        if m:
            n = re.search(r'(\d+)---\.html', m.group(1))
            if n:
                return int(n.group(1))
        pages = [int(x) for x in re.findall(r'title="第(\d+)页"', text)]
        return max(pages) if pages else 0

    # 搜索元信息：paging-meta 的 data-page/data-total + ajax-total 的准确总数
    def _search_meta(self, text):
        total = 0
        pagecount = 0
        m = re.search(r'id="paging-meta"[^>]*data-page="(\d+)"[^>]*data-total="(\d+)"', text, re.S)
        if m:
            pagecount = int(m.group(2))
        t = re.search(r'id="ajax-total"[^>]*>(\d+)</span>', text, re.S)
        if t:
            total = int(t.group(1))
        if pagecount < 1:
            n = re.search(r'id="paging-meta"[^>]*data-total="(\d+)"', text, re.S)
            if n:
                pagecount = int(n.group(1))
        return total, pagecount

    # HTML 获取：显式 UTF-8 解码；feikuai.in 的 Content-Type 带 charset，仍用 content 防壳端乱码
    def _html(self, url):
        text = self._fetch(url)
        if text:
            return text
        # 多候选探测给 15 秒墙钟，防止四域逐个超时把一次详情拖到一分钟以上
        deadline = time.time() + 15
        for mirror in self._cands():
            if not mirror or mirror == self.base:
                continue
            if time.time() > deadline:
                break
            alt = url.replace(self.base, mirror, 1)
            text = self._fetch(alt)
            if text:
                self.base = mirror
                self.headers['Referer'] = self.base + '/'
                return text
        return ''

    # 网络层：复用 Session、失败冷却、403/429 移动 UA 重试一次；最多两次请求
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
                r = self.session.get(url, headers=h, timeout=(8, 25), allow_redirects=True,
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

    # 直链验真：m3u8 必须见 #EXTM3U，mp4 见 ftyp；不看状态码就判可播会把广告壳当真链
    # ffzy 线路在本机会重置连接，所以 _source_parts 先排实测可连的线路，坏的放最后
    def _probe(self, url):
        try:
            h = dict(self.headers)
            h['Range'] = 'bytes=0-2047'
            h['Referer'] = self.base + '/'
            r = self.session.get(url, headers=h, timeout=(6, 15), allow_redirects=True,
                                 proxies=self.session.proxies or None, verify=True)
            if r.status_code not in (200, 206) or not r.content:
                return False
            data = r.content[:4096]
            ctype = str(r.headers.get('Content-Type') or '').lower()
            if url.lower().split('?')[0].endswith('.m3u8'):
                return data.startswith(b'#EXTM3U')
            return data.startswith(b'#EXTM3U') or b'ftyp' in data[:32] or ctype.startswith('video/')
        except Exception:
            return False

    # 属性抽取：取第一个匹配的 title 等属性并做实体还原
    def _attr(self, text, name):
        m = re.search(r'%s="([^"]*)"' % re.escape(name), str(text or ''), re.S)
        return self._clean(m.group(1)) if m else ''

    # 多属性封面：data-original / data-local / data-remote 依次取第一个非空值
    def _first_attr(self, text, names):
        for name in names:
            v = self._attr(text, name)
            if v and 'img-bj-k-1' not in v:
                return v
        return ''

    # 标签/属性清理：去标签、还原实体、压缩空白，并去掉站方标题里的零宽空格
    def _clean(self, value):
        s = re.sub(r'<[^>]+>', '', str(value or ''))
        s = html.unescape(s).replace('\u00a0', ' ')
        s = s.replace('\u200b', '').replace('\u200e', '').replace('\u200f', '').replace('\ufeff', '')
        return re.sub(r'\s+', ' ', s).strip()

    # 字段抽取：正则捕获组去标签后返回；无命中返回空串
    def _field(self, text, pattern):
        m = re.search(pattern, str(text or ''), re.S)
        return self._clean(m.group(1)) if m else ''

    # 单条线路超过 1900 字节时切段，防止壳端截断长剧；段名保持顺序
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

    # 页码归一化：非法、0、负数统一回 1，保证返回 page 与请求一致
    def _pg(self, pg):
        try:
            page = int(pg)
        except Exception:
            page = 1
        return page if page > 0 else 1

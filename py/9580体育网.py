"""
@header({
  searchable: 1,
  filterable: 1,
  quickSearch: 1,
  title: '9580看球网',
  lang: 'hipy'
})
"""

# -*- coding: utf-8 -*-
# 9580看球网 (https://www.9580.cc) 采集源
#
# 实测依据 (2026-12-09, 反编译+抓包双证, 见文件头注释):
# - 站是体育赛事直播站 (足球/篮球), 不是影视站; 无剧集、无封面图。
# - 分类 (导航实测): 首页 / | 足球 /zuqiu/ | 篮球 /lanqiu/ |
#   热门 /remen/ | 回放 /huifang/。
# - 赛程数据源是 JSON 接口 GET /api/matches.php, 返回
#   {"ok":true,"updated":"...","count":149,"matches":[...]}。
#   每场: id "wy_4628403", league, home, away, start, end,
#   sport football/basketball, score "" 或 "1-1",
#   lines [{"name":"线路1","url":"https://...m3u8","type":"m3u8"}]。
#   接口参数实测无效 (date/sport/past 均返回同一份当前赛程)。
# - 详情页 /zuqiu/{数字id}.html 与 /lanqiu/{数字id}.html;
#   同一份赛程 JSON 也嵌在页面 <script>window.PAGE={...} 里
#   (data.matches), 当前场由 PAGE.key 指定。
# - 回放: /huifang/ 页的 window.PAGE.past 有最近 3 天 292 场
#   已结束比赛, 但 past 条目没有 score 也没有 lines;
#   回放详情页的 PAGE.match 同样没有 lines。
#   config.js 里也没有配任何真实回放链接 (只有占位示例),
#   所以回放目前只有列表、没有可播地址。
# - 搜索: 网站搜索框是页面内前端过滤, 不产生搜索结果页 URL;
#   源里用接口数据在本地按联赛/球队/开赛时间过滤, 效果等同。
# - 直播线路: 线路1 https://hello.ooo0ooo.top/live/{id}.m3u8 (无签名);
#   线路2 https://pul-tenm.gkykp.com/live/sd-1-{id}.m3u8?txSecret=..&txTime=..
#   (腾讯云签名, 有时效)。详情页现取现用, 签名是新鲜的。
#   app.js 注释证实: 直播请求带本站 Referer, 回放请求不带 Referer。
#
# 未实证、不要当作已修好:
# - 实际播放: 2026-12-09 20:26-20:28 两场直播中比赛
#   (泰联杯 曼谷FC 0-2 武里南联、乌克超 科瓦利夫卡科洛斯 1-1 普莱西亚)
#   在浏览器里两条线路都显示“当前线路暂时没有信号”;
#   沙盒 curl 直取 8 条 live m3u8 也是 404/403。
#   可能是当刻流本身断了, 也可能是 CDN 挡了机房 IP。
#   本源只如实把网站给的线路交给 TVBox, 播放是否出画面
#   必须由用户在手机/TVBox 真机上验证。

import json
import re
import time

try:
    from base.spider import Spider as BaseSpider
except Exception:
    BaseSpider = object


class Spider(BaseSpider):
    def getName(self):
        return '9580看球网'

    def init(self, extend=''):
        self.extend = extend
        self.host = 'https://www.9580.cc'
        self.api = self.host + '/api/matches.php'
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Linux; Android 11; Pixel 5) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0 Mobile Safari/537.36',
            'Referer': self.host + '/',
        }
        self._matches_cache = None
        self._matches_at = 0
        self._page_cache = {}

    # ---------------- 基础 ----------------

    def homeContent(self, filter):
        classes = [
            {'type_name': '全部比赛', 'type_id': 'home'},
            {'type_name': '足球', 'type_id': 'zuqiu'},
            {'type_name': '篮球', 'type_id': 'lanqiu'},
            {'type_name': '热门', 'type_id': 'remen'},
            {'type_name': '回放', 'type_id': 'huifang'},
        ]
        return {'class': classes, 'filters': {}}

    def homeVideoContent(self):
        # 首页推荐: 正在直播的场次
        try:
            ms = self._matches()
        except Exception:
            return {'list': []}
        live = [m for m in ms if (m.get('score') or '').strip()]
        return {'list': [self._to_vod(m) for m in self._sort_matches(live)[:30]]}

    # ---------------- 数据 ----------------

    def _fetch(self, url):
        try:
            import requests
            r = requests.get(url, headers=self.headers, timeout=15)
            if r.status_code == 200:
                return r.text
        except Exception:
            pass
        try:
            import urllib.request
            req = urllib.request.Request(url, headers=self.headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.read().decode('utf-8', 'ignore')
        except Exception:
            pass
        try:
            return self.fetch(url, self.headers)
        except Exception:
            return ''

    def _matches(self):
        # 接口 60 秒内复用一次, 避免一次分类加载反复请求
        now = time.time()
        if self._matches_cache is not None and now - self._matches_at < 60:
            return self._matches_cache
        txt = self._fetch(self.api)
        ms = []
        try:
            data = json.loads(txt)
            if isinstance(data, dict):
                ms = data.get('matches') or []
        except Exception:
            ms = []
        if not ms:
            # 兜底: 首页 HTML 里 window.PAGE.data.matches 是同一份数据
            html = self._fetch(self.host + '/')
            ms = self._page_matches(html)
        self._matches_cache = ms
        self._matches_at = now
        return ms

    def _page_html(self, path):
        if path not in self._page_cache:
            self._page_cache[path] = self._fetch(self.host + path)
        return self._page_cache[path]

    def _page_json(self, html):
        # window.PAGE={...};</script>  括号配对扫描, 不依赖正则贪婪匹配
        if not html:
            return {}
        idx = html.find('window.PAGE=')
        if idx < 0:
            return {}
        start = html.find('{', idx)
        if start < 0:
            return {}
        depth = 0
        in_str = False
        esc = False
        for i in range(start, len(html)):
            ch = html[i]
            if in_str:
                if esc:
                    esc = False
                elif ch == '\\':
                    esc = True
                elif ch == '"':
                    in_str = False
            else:
                if ch == '"':
                    in_str = True
                elif ch == '{':
                    depth += 1
                elif ch == '}':
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(html[start:i + 1])
                        except Exception:
                            return {}
        return {}

    def _page_matches(self, html):
        page = self._page_json(html)
        data = page.get('data') or {}
        return data.get('matches') or []

    # ---------------- 列表 ----------------

    def _sport_path(self, m):
        return 'lanqiu' if (m.get('sport') or '') == 'basketball' else 'zuqiu'

    def _match_id(self, m):
        raw = str(m.get('id') or '')
        return raw[3:] if raw.startswith('wy_') else raw

    def _vod_id(self, m):
        return '%s/%s' % (self._sport_path(m), self._match_id(m))

    def _status(self, m):
        score = (m.get('score') or '').strip()
        start = (m.get('start') or '').strip()
        end = (m.get('end') or '').strip()
        now = time.strftime('%Y-%m-%d %H:%M', time.localtime())
        if score:
            if end and now >= end[:16]:
                return '已结束 %s' % score
            return '直播中 %s' % score
        if start:
            if now >= start[:16]:
                return '已结束'
            day = '今天' if start[:10] == now[:10] else ('明天' if start[:10] == time.strftime('%Y-%m-%d', time.localtime(time.time() + 86400)) else start[5:10])
            return '%s %s 未开始' % (day, start[11:16])
        return ''

    def _to_vod(self, m):
        name = '%s %s vs %s' % (m.get('league') or '', m.get('home') or '', m.get('away') or '')
        return {
            'vod_id': self._vod_id(m),
            'vod_name': name.strip(),
            'vod_pic': '',  # 本站比赛无封面图
            'vod_remarks': self._status(m),
            'vod_year': (m.get('start') or '')[:4],
            'vod_area': '',
            'vod_score': (m.get('score') or '').strip(),
            'vod_content': '',
            'vod_tag': m.get('league') or '',
        }

    def _sort_matches(self, ms):
        # 直播中在前, 再按开赛时间
        def key(m):
            live = 0 if (m.get('score') or '').strip() else 1
            return (live, m.get('start') or '')
        return sorted(ms, key=key)

    def _dedup(self, ms):
        seen = set()
        out = []
        for m in ms:
            mid = self._match_id(m)
            if not mid or mid in seen:
                continue
            seen.add(mid)
            out.append(m)
        return out

    def categoryContent(self, tid, pg, filter, extend):
        if str(pg) != '1':
            return {'list': [], 'page': int(pg), 'pagecount': 1, 'limit': 100, 'total': 0}
        try:
            ms = self._matches()
        except Exception:
            ms = []
        by_id = {}
        for m in ms:
            by_id[self._match_id(m)] = m

        if tid == 'huifang':
            # 回放: /huifang/ 页 window.PAGE.past, 最近 3 天 292 场,
            # 条目无 score、无 lines, 只有列表。
            page = self._page_json(self._page_html('/huifang/'))
            past = page.get('past') or []
            past = self._dedup(past)
            past.sort(key=lambda m: m.get('start') or '', reverse=True)
            vods = []
            for m in past:
                v = self._to_vod(m)
                v['vod_remarks'] = '已结束'
                vods.append(v)
            return {'list': vods, 'page': 1, 'pagecount': 1, 'limit': 300, 'total': len(vods)}

        if tid == 'remen':
            # 热门: /remen/ 页渲染的 s-item 锚点顺序即网站热门顺序,
            # 用接口数据补全每场信息。
            html = self._page_html('/remen/')
            ids = []
            seen = set()
            for mid in re.findall(r'href="/(?:zuqiu|lanqiu)/(\d+)\.html"', html or ''):
                if mid not in seen:
                    seen.add(mid)
                    ids.append(mid)
            vods = []
            for mid in ids:
                m = by_id.get(mid)
                if m:
                    vods.append(self._to_vod(m))
            if not vods:
                # 兜底: 直播中的场次
                live = [m for m in ms if (m.get('score') or '').strip()]
                vods = [self._to_vod(m) for m in self._sort_matches(live)]
            return {'list': vods, 'page': 1, 'pagecount': 1, 'limit': 100, 'total': len(vods)}

        if tid == 'zuqiu':
            ms = [m for m in ms if (m.get('sport') or '') == 'football']
        elif tid == 'lanqiu':
            ms = [m for m in ms if (m.get('sport') or '') == 'basketball']
        # home: 全部
        ms = self._dedup(ms)
        vods = [self._to_vod(m) for m in self._sort_matches(ms)]
        return {'list': vods, 'page': 1, 'pagecount': 1, 'limit': 200, 'total': len(vods)}

    # ---------------- 详情 ----------------

    def _find_match_in_page(self, page, vod_id):
        key = 'wy_' + vod_id.split('/')[-1]
        data = page.get('data') or {}
        for m in (data.get('matches') or []):
            if str(m.get('id')) == key:
                return m
        m = page.get('match') or {}
        if str(m.get('id')) == key:
            return m
        for m in (page.get('past') or []):
            if str(m.get('id')) == key:
                return m
        return None

    def detailContent(self, ids):
        vod_id = ids[0] if isinstance(ids, (list, tuple)) else ids
        sport = vod_id.split('/')[0] if '/' in vod_id else 'zuqiu'
        html = self._fetch('%s/%s.html' % (self.host, vod_id))
        page = self._page_json(html)
        m = self._find_match_in_page(page, vod_id)
        if not m:
            # 兜底: 接口数据里找 (详情页 PAGE.data.matches 也是同一份)
            for cand in self._matches():
                if self._vod_id(cand) == vod_id:
                    m = cand
                    break
        if not m:
            return {'list': []}
        v = self._to_vod(m)
        lines = m.get('lines') or []
        # 只留带 url 的线路; type 为空是未开赛场次, 线路仍照网站原样给
        lines = [l for l in lines if (l.get('url') or '').strip()]
        if lines:
            play_from = []
            play_url = []
            for l in lines:
                name = (l.get('name') or '线路').strip()
                play_from.append(name)
                play_url.append('直播$%s' % l['url'].strip())
            v['vod_play_from'] = '$$$'.join(play_from)
            v['vod_play_url'] = '$$$'.join(play_url)
        else:
            # 回放/已结束场次: 网站数据里没有可播地址, 不编造
            v['vod_play_from'] = '9580'
            v['vod_play_url'] = '暂无回放$%s/%s.html' % (self.host, vod_id)
            v['vod_remarks'] = (v.get('vod_remarks') or '') + '·暂无回放'
        v['vod_content'] = '%s %s vs %s, %s开赛' % (
            m.get('league') or '', m.get('home') or '', m.get('away') or '', m.get('start') or '')
        return {'list': [v]}

    # ---------------- 搜索 ----------------

    def _alias_map(self):
        # window.PAGE.alias: {"英格兰超级联赛": "英超", ...}
        # 搜“英超”也要命中联赛名是“英格兰超级联赛”的场次
        try:
            page = self._page_json(self._page_html('/'))
            return page.get('alias') or {}
        except Exception:
            return {}

    def searchContent(self, key, quick, pg=1):
        if quick:
            # TVBox 会把 quick 搜索和正式搜索叠加, 造成重复; 只留正式搜索
            return {'list': [], 'page': 1, 'pagecount': 1}
        key = (key or '').strip()
        if not key:
            return {'list': [], 'page': 1, 'pagecount': 1}
        try:
            ms = self._matches()
        except Exception:
            ms = []
        alias = self._alias_map()
        # 联赛别名双向展开: 查“英超”-> 英格兰超级联赛; 查全名 -> 短名
        keys = {key}
        if key in alias:
            keys.add(alias[key])
        for full, short in alias.items():
            if short == key:
                keys.add(full)
        out = []
        for m in ms:
            hay = ' '.join([
                m.get('league') or '',
                m.get('home') or '',
                m.get('away') or '',
                m.get('start') or '',
            ])
            if any(k and k in hay for k in keys):
                out.append(m)
        out = self._dedup(out)
        vods = [self._to_vod(m) for m in self._sort_matches(out)[:50]]
        return {'list': vods, 'page': 1, 'pagecount': 1}

    def searchContentPage(self, key, quick, pg):
        return self.searchContent(key, quick, pg)

    # ---------------- 播放 ----------------

    def playerContent(self, flag, id, vipFlags=None):
        url = (id or '').strip()
        if url.endswith('.m3u8'):
            # 直播线路按网站做法带本站 Referer;
            # 沙盒/云浏览器实测当刻两条线路均未出画面 (见文件头),
            # 这里只如实回传网站给的地址, 不保证当刻能播。
            return {
                'parse': 0,
                'url': url,
                'header': {
                    'User-Agent': self.headers['User-Agent'],
                    'Referer': self.host + '/',
                },
            }
        # 详情页地址等非直链: 交给 TVBox 自行解析
        return {'parse': 1, 'url': url}

    def localProxy(self, param):
        return [404, 'text/plain', b'', {}]

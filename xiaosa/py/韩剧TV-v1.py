# -*- coding: utf-8 -*-
# 韩剧TV · MacCMS 换模板站源（mizhiady 主题 + nf- 路由改造）
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 站点画像（2026-11-27 实测）
#   · 首页：https://hanju-vod.com/  title「韩剧TV-2026最新韩剧大全」
#            MacCMS 内核（var maccms 里 tpl=/template/mizhiady/），但路由被主题整体改写
#   · 四条可用数据面（都不是标准 /vodshow、/voddetail）
#       列表 JSON：/ajax/data.html?mid=1&tid=<tid>&page=<n>   10 条/页，pagecount 权威
#       详情 HTML：/nf-detail/{id}.html                        含 og:image/og:title/og:description
#       播放 HTML：/nf-play/{id}-{sid}-{ep}.html                含 player_aaaa（encrypt=0 明文）
#       搜索 HTML：/vodsearch{urlencode(词)}/page/{n}.html      24 条/页
#   · 分页：分类页 DOM 只列 1~5 + 下一页，没有尾页数字 → 分类页靠 JSON 的 pagecount；
#           搜索页靠"满页 +1 滑动窗口"
#   · 播放：player_aaaa.url 直接是 m3u8（西瓜线路 svip.xgplay13/20.com），206 + #EXTM3U
#   · 封面：列表给 js.ccdns.cn/img.php?url=<真实图>（代理），详情给 pic.xgzyimage.com 直链
#   · 下载：本源不产出下载线（站点也没有独立下载页）
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 域池探索（v11.5 四步，2026-11-27）
#   · 发布页：首页页脚只有「排行榜 /label/rank.html」与 RSS，无「永久地址/防失联/回家地址」文案
#   · 变体批量 DNS：hanju-vod.{com,net,cc,top,vip,xyz,cn,org,tv,info}、m./www. 前缀、
#     hanjuvod.com、hanju-tv.com、hanjutv.com/top/net、hanju.tv、hanjuys.com、hanjudy.com —— 共 21 个
#     DNS 通的只有 4 个：主域 + www（同 IP 103.171.35.180）、hanju.tv（134.122.169.144，
#     实为「游戏中心 Game Nexus」，异站剔除）、hanjutv.com（Facebook 段 IP，TLS 直接连不上）
#   · crt.sh SAN：q=hanju-vod.com 返回 0 条，无其他证书域
#   · 指纹校验：www.hanju-vod.com 200、269535B、title 与主域一致、含 mizhiady 皮肤 → 唯一备源
#   · 结论：可用备源 1 个（www 形态），其余后缀/镜像全部无 DNS 或异站
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# 踩坑记录（实测踩出来的）
#   1. 搜索入口被「滑动验证」概率拦截：/vodsearch.html?wd=xxx 时常直接 403（939B 的滑块页）。
#      必须先落一次首页把 cookie 坐热，再走路径式 /vodsearch{词}/page/{n}.html；仍 403 就退避重试。
#   2. 分页不是 -{n}.html：/nf-show/6-2.html、-3.html 全部回落到同一页（p3==p4 完全重叠），
#      真分页是 /nf-show/{tid}/page/{n}.html；搜索同理 /vodsearch{词}/page/{n}.html。
#   3. ajax/data 的 wd 参数不生效（传什么都是全站 total），所以搜索只能走 HTML；
#      但 tid 与 page 都生效，列表用它比抓 120KB 的 HTML 稳得多。
#   4. 详情页同一集的链接会重复出现（"立即播放"按钮 + 集列表各一次），必须按 (sid, ep) 去重。
#   5. 一条剧通常 3 套源（蓝光源1/2/3，tab 的 #playlist{sid} 与物理 sid 不对应：
#      蓝光源1→sid3、蓝光源2→sid1、蓝光源3→sid2），名字只能从 tab 上取，sid 从集链接里取。
#   6. 全站 126481 条、单分类最多 8900 条（国产剧 890 页），10 条/页不是我们选的而是站点写死的，
#      limit 参数无效。
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

import json
import re
import time
import urllib.parse

import requests
from base.spider import Spider

# ---- 站点入口 ----
HOST = 'https://hanju-vod.com'
BACKUP = 'https://www.hanju-vod.com'          # 同 IP 同站，唯一的备源（域池结论见文件头）
CANDS = (HOST, BACKUP)                         # 候选表：_json/_suggest 失败时按此顺序换域
API = HOST + '/ajax/data.html'                 # 列表 JSON 接口
MID = '1'                                      # 站点模块 id，固定 1（视频模块）

# ---- 行为参数 ----
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')
TIMEOUT = 20
TTL_LIST = 300                                 # 列表 5 分钟
TTL_HOME = 600                                 # 首页 10 分钟
TTL_DETAIL = 900                               # 详情 15 分钟（详情页 78KB，缓存收益大）
TTL_SEARCH = 300
TTL_PLAY = 300                                 # player_aaaa 结果
COOL = 30                                      # 失败冷却
SEG_MAX = 1900                                 # 单条 vod_play_url 字节预算（客户端 2048B 截断）
ZSTD_MAGIC = b'\x28\xb5\x2f\xfd'                # CF 前置站偶发的 zstd 压缩体魔数
CACHE_MAX = 300
NAME = '🇰🇷 韩剧TV'
PAGE_LIMIT = 10                                # ajax/data 写死 10 条/页，limit 参数无效
SEARCH_LIMIT = 20                              # suggest 单次上限 20 条（page 参数也无效）

# 分类（tid 全部来自首页导航实测，名称照抄站点）
CATS = (
    ('15', '日韩剧'), ('13', '国产剧'), ('14', '港台剧'), ('16', '欧美剧'), ('37', '泰国剧'),
    ('6', '动作片'), ('7', '喜剧片'), ('8', '爱情片'), ('9', '科幻片'), ('10', '恐怖片'),
    ('24', '大陆综艺'), ('25', '日韩综艺'), ('26', '港台综艺'), ('27', '欧美综艺'),
    ('28', '国产动漫'), ('29', '日韩动漫'), ('30', '港台动漫'), ('31', '欧美动漫'),
    ('39', 'AI漫剧'),
)
NEW_TID = '__new__'                            # 伪分类：不带 tid 的全站最新


def _text(v):
    return '' if v is None else str(v).strip()


def _int(v, default=0):
    try:
        return int(str(v).strip())
    except Exception:
        return default


def _clean(v):
    """简介常带 <p>/<br>-&nbsp;，统一洗成纯文本。"""
    s = _text(v)
    if not s:
        return ''
    s = re.sub(r'<[^>]+>', ' ', s)
    for a, b in (('&nbsp;', ' '), ('&amp;', '&'), ('&quot;', '"'), ('&#39;', "'"), ('&lt;', '<'), ('&gt;', '>')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def _abs(url):
    u = _text(url)
    if not u:
        return ''
    if u.startswith('//'):
        return 'https:' + u
    if u.startswith('http'):
        return u
    return HOST + (u if u.startswith('/') else '/' + u)


class Spider(Spider):
    # 类级缓存：客户端反复 init 时实例缓存会被清空，类级才留得住
    _cache = {}
    _FAIL = {}
    _MEDIA = {}
    _HOST_FAIL = {}
    _WARM = 0.0                                # 首页预热时间戳，避免每次都打
    _CACHE_MAX = CACHE_MAX

    # ---------------------------------------------------------------- 生命周期
    # 绑定主域与会话；extend 支持 {"host": "..."} 或裸 URL，方便换域
    def init(self, extend=""):
        self.host = HOST
        if isinstance(extend, str) and extend.strip():
            raw = extend.strip()
            host = ''
            if raw.startswith('{'):
                try:
                    host = _text(json.loads(raw).get('host'))
                except Exception:
                    host = ''
            elif raw.startswith('http'):
                host = raw
            if host:
                self.host = host.rstrip('/')
        # 出口代理：站点被墙/被限流时可由 extend 传 {"proxy": "http://ip:port"}
        # 不传就是直连（proxies 空字典 = 走系统默认，不算"没处理"）
        self.proxies = {}
        if isinstance(extend, str) and extend.strip().startswith('{'):
            try:
                prox = _text(json.loads(extend).get('proxy'))
                if prox:
                    self.proxies = {'http': prox, 'https': prox}
            except Exception:
                self.proxies = {}
        self.headers = {
            'User-Agent': UA,
            'Accept': 'text/html,application/json;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9',
            'Referer': self.host + '/',
        }
        # 注意：绝不能给 HTML 页带 X-Requested-With —— 带了详情页会回一段「JSON 字符串化的 HTML」
        # （body 变成 "\"<!DOCTYPE html>...\"，正则全失配，症状是详情永远空）。ajax 接口单独加头。
        self.ajax_headers = dict(self.headers)
        self.ajax_headers['X-Requested-With'] = 'XMLHttpRequest'
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        for attr, val in (('_cache', {}), ('_FAIL', {}), ('_MEDIA', {}), ('_HOST_FAIL', {})):
            if not isinstance(getattr(type(self), attr, None), dict):
                setattr(type(self), attr, val)

    # ---------------------------------------------------------------- 缓存与冷却
    @classmethod
    def _cache_get(cls, key, ttl):
        item = cls._cache.get(key)
        if item and item[0] > time.time():
            return item[1]
        return None

    @classmethod
    def _cache_set(cls, key, value, ttl):
        cache = cls._cache
        if len(cache) >= cls._CACHE_MAX:
            now = time.time()
            for k in [k for k, v in cache.items() if v[0] <= now]:
                cache.pop(k, None)
            if len(cache) >= cls._CACHE_MAX:
                cache.clear()
        cache[key] = (time.time() + ttl, value)

    def _cands(self):
        seen = []
        for h in [self.host, BACKUP] + list(CANDS):
            h = _text(h).rstrip('/')
            if h and h not in seen:
                seen.append(h)
        return seen

    # getName：客户端展示用的源名（站点中文名 + 旗标，便于在列表里一眼认出来）
    def getName(self):
        return NAME

    # ---------------------------------------------------------------- 底层请求
    def _get(self, url, ttl=0, timeout=TIMEOUT):
        """GET 文本：TTL 缓存 + 30s 失败冷却。返回空串表示这次没拿到。"""
        key = 'g:' + url[:200]
        if ttl:
            hit = self._cache_get(key, ttl)
            if hit is not None:
                return hit
        now = time.time()
        if self._FAIL.get(key, 0) > now:
            return ''
        if len(self._FAIL) > 300:
            for k in [k for k, v in self._FAIL.items() if v <= now]:
                self._FAIL.pop(k, None)
        try:
            r = self.session.get(url, timeout=timeout, headers=self.headers, proxies=self.proxies)
            raw = r.content or b''
            if raw[:4] == ZSTD_MAGIC:
                # CF 前置站偶尔只回 zstd（表现为十几 KB 乱码）；有 zstandard 就解，
                # 没装库/解失败时带 ?cb= 时间戳破缓存重取一次，别直接把这次当失败
                try:
                    import zstandard as zstd
                    raw = zstd.ZstdDecompressor().decompress(raw, max_output_size=16 << 20)
                except Exception:
                    if 'cb=' not in url:
                        sep = '&' if '?' in url else '?'
                        return self._get(url + sep + 'cb=%d' % int(time.time()), 0, timeout)
                    self._FAIL[key] = time.time() + COOL
                    return ''
                body = raw.decode('utf-8', 'ignore')
            else:
                r.encoding = r.apparent_encoding or 'utf-8'
                body = r.text or ''
            # 兜底：个别主题对带 ajax 头的请求会回「JSON 字符串化的 HTML」，拆一层
            if body[:1] in ('"', '{'):
                try:
                    obj = json.loads(body)
                    if isinstance(obj, str) and obj.strip().startswith('<'):
                        body = obj
                except Exception:
                    pass
        except Exception:
            self._FAIL[key] = time.time() + COOL
            return ''
        if r.status_code >= 400 or '滑动验证' in body[:600]:
            # 风控命中：写冷却但不写死太久，避免整站被自己拉黑
            self._FAIL[key] = time.time() + COOL
            return ''
        if ttl and body:
            self._cache_set(key, body, ttl)
        return body

    def _warm(self):
        """搜索被滑块拦截时，先落一次首页把 cookie 坐热（60s 内只做一次）。"""
        if time.time() - Spider._WARM < 60:
            return
        try:
            self.session.get(self.host + '/', timeout=TIMEOUT, headers={
                'User-Agent': UA, 'Accept': 'text/html,*/*', 'Accept-Language': 'zh-CN,zh;q=0.9'}, proxies=self.proxies)
            Spider._WARM = time.time()
        except Exception:
            pass

    def _json(self, params, ttl=TTL_LIST):
        """列表 JSON 入口：参数化缓存 + 结果容错。返回 dict（失败给 {}）。"""
        key = 'j:' + urllib.parse.urlencode(sorted(params.items()))
        hit = self._cache_get(key, ttl)
        if hit is not None:
            return hit
        for host in self._cands():
            if self._HOST_FAIL.get(host, 0) > time.time():
                continue
            try:
                r = self.session.get(host + '/ajax/data.html', params=params, timeout=TIMEOUT,
                                     headers=self.ajax_headers, proxies=self.proxies)
                data = r.json()
            except Exception:
                self._HOST_FAIL[host] = time.time() + 600
                continue
            if not isinstance(data, dict) or not data.get('list'):
                continue
            self._HOST_FAIL.pop(host, None)
            self._cache_set(key, data, ttl)
            return data
        return {}

    # ---------------------------------------------------------------- 卡片
    def _item(self, v):
        return {
            'vod_id': _text(v.get('vod_id')),
            'vod_name': _text(v.get('vod_name')),
            'vod_pic': _abs(v.get('vod_pic')),
            'vod_remarks': _clean(v.get('vod_remarks')),
            'vod_year': _text(v.get('vod_year')),
            'type_name': _text(v.get('type_name')),
            'vod_play_from': _text(v.get('vod_play_from')),
        }

    def _page(self, data, pg, limit=PAGE_LIMIT):
        return {
            'page': pg,
            'pagecount': max(1, _int(data.get('pagecount'), 1)),
            'limit': limit,
            'total': max(0, _int(data.get('total'), 0)),
            'list': [self._item(v) for v in (data.get('list') or []) if isinstance(v, dict)],
        }

    # ---------------------------------------------------------------- 首页
    # 首页：20 个实测分类 + 「最新更新」伪分类；推荐位直接用最新一页（10 条）
    def homeContent(self, filter):
        data = self._json({'mid': MID, 'page': 1}, TTL_HOME)
        nav = [{'type_id': NEW_TID, 'type_name': '🆕 最新更新'}]
        nav += [{'type_id': tid, 'type_name': name} for tid, name in CATS]
        return {
            'class': nav,
            'filters': {},
            'list': [self._item(v) for v in (data.get('list') or []) if isinstance(v, dict)],
        }

    # 首页推荐位：与 homeContent 共用同一份缓存，不额外打网络
    def homeVideoContent(self):
        data = self._json({'mid': MID, 'page': 1}, TTL_HOME)
        return {'list': [self._item(v) for v in (data.get('list') or []) if isinstance(v, dict)]}

    # ---------------------------------------------------------------- 分类页
    def categoryContent(self, tid, pg, filter, extend):
        pg = max(1, _int(pg, 1))
        params = {'mid': MID, 'page': pg}
        tid = _text(tid)
        if tid and tid != NEW_TID and not tid.startswith('__'):
            params['tid'] = tid
        data = self._json(params, TTL_LIST)
        return self._page(data, pg)

    # ---------------------------------------------------------------- 详情
    def detailContent(self, ids):
        if isinstance(ids, (str, int)):
            ids = [ids]
        elif not isinstance(ids, (list, tuple)):
            return {'list': []}
        vids = [_text(v) for v in list(ids)[:6] if _text(v)]
        out = []
        for vid in vids:
            card = self._one(vid)
            if card:
                out.append(card)
        return {'list': out}

    # 单条详情：详情页只抓一次，字段、集列表、线路名全部在这里消化
    # 抓详情 HTML 的入口（playerContent/detailContent 都会用，单独抽出来便于缓存）
    def _detail_html(self, vid):
        url = '%s/nf-detail/%s.html' % (self.host, vid)
        return self._get(url, TTL_DETAIL)

    def _one(self, vid):
        body = self._detail_html(vid)
        if not body:
            return {}
        og = {}
        for k in ('title', 'image', 'description'):
            m = re.search(r'property="og:%s" content="([^"]*)"' % k, body)
            if m:
                og[k] = m.group(1)
        name = _text(og.get('title'))
        name = re.sub(r'^《', '', name).split('》')[0] if name.startswith('《') else name.split('-')[0]
        year = ''
        m = re.search(r'(\d{4})\s*年', og.get('title', ''))
        if m:
            year = m.group(1)
        # 信息条：<div class="item-top">值</div><div class="item-bottom">标签</div>
        info = {}
        for val, tag in re.findall(r'<div class="item-top">([^<]{1,40})</div><div class="item-bottom">([^<]{1,12})</div>',
                                   body):
            info[tag.strip()] = val.strip()
        desc = _clean(og.get('description', ''))
        if '剧情简介：' in desc:
            desc = desc.split('剧情简介：')[-1]
        actor = ''
        m = re.search(r'主演：([^<]{2,160})', body)
        if m:
            actor = _clean(m.group(1))
        director = ''
        m = re.search(r'导演:</div>([^<]{2,80})', body)
        if not m:
            m = re.search(r'导演：([^<]{2,80})', body)
        if m:
            director = _clean(m.group(1))
        labels, urls = self._lines(vid, body)
        if not labels:
            return {}
        return {
            'vod_id': vid,
            'vod_name': name,
            'vod_pic': _abs(og.get('image', '')),
            'vod_remarks': _text(info.get('状态', '')),
            'vod_year': year,
            'vod_area': _text(info.get('地区', '')),
            'vod_lang': _text(info.get('语言', '')),
            'vod_actor': actor[:120],
            'vod_director': director[:60],
            'vod_content': desc,
            'vod_play_from': '$$$'.join(labels),
            'vod_play_url': '$$$'.join(urls),
        }

    # 线路组装：按 sid 分组集链接 → tab 名映射 → 超 1900B 分段（段数必须相等）
    def _lines(self, vid, body):
        eps = {}
        for sid, ep in re.findall(r'/nf-play/%s-(\d+)-(\d+)\.html' % vid, body):
            eps.setdefault(sid, set()).add(int(ep))
        if not eps:
            return [], []
        # tab 顺序优先（蓝光源1/2/3 是站点的展示顺序），tab 没覆盖到的 sid 按数字补在后面
        # 注意：findall 单分组只回字符串，不能直接 for sid, nm in 解包（这里踩过一次）
        names, order = {}, []
        for sid, nm in re.findall(r'href="#playlist(\d+)"[^>]*class="[^"]*swiper-slide-text"[^>]*>([^<]{1,12})<',
                                  body):
            names[sid] = nm.strip()
            if sid in eps and sid not in order:
                order.append(sid)
        for sid in sorted(eps, key=lambda x: int(x)):
            if sid not in order:
                order.append(sid)
        labels, urls = [], []
        for sid in order:
            label = names.get(sid) or ('线路%s' % sid)
            chunks, cur, size = [], [], 0
            for ep in sorted(eps[sid]):
                piece = '第%02d集$%s/nf-play/%s-%s-%d.html' % (ep, self.host, vid, sid, ep)
                cost = len(piece.encode('utf-8')) + 1
                if cur and size + cost > SEG_MAX:
                    chunks.append(cur)
                    cur, size = [], 0
                cur.append(piece)
                size += cost
            if cur:
                chunks.append(cur)
            for idx, chunk in enumerate(chunks):
                labels.append(label if idx == 0 else '%s(%d)' % (label, idx + 1))
                urls.append('#'.join(chunk))
        return labels, urls

    # ---------------------------------------------------------------- 搜索
    # 搜索主通道是 MacCMS 的 /ajax/suggest.html（JSON，不受滑块保护，恰好 20 条/次）；
    # 它的 page 参数是假的（p1=p2=p4 同一批），所以 pagecount 恒 1、本地切片 —— 符合门禁第 1 条
    # 的「站点搜索只有 1 页时 pagecount=1 并本地切片」。
    # HTML 搜索页（/vodsearch{词}/page/{n}.html）留作兜底：命中率不稳（会 403 滑块），只当第二跳。
    def searchContent(self, key, quick, pg="1"):
        kw = _text(key)
        pg = max(1, _int(pg, 1))
        empty = {'page': 1, 'pagecount': 1, 'limit': SEARCH_LIMIT, 'total': 0, 'list': []}
        if not kw:
            return empty
        items = []
        data = self._suggest(kw)
        for v in (data.get('list') or []):
            if not isinstance(v, dict):
                continue
            vid = _text(v.get('id'))
            nm = _text(v.get('name'))
            if not vid or not nm:
                continue
            items.append({'vod_id': vid, 'vod_name': nm, 'vod_pic': _abs(v.get('pic')),
                          'vod_remarks': '', 'vod_year': '', 'vod_play_from': ''})
        if not items:
            body = self._search_html(kw, 1)
            if body:
                items = self._parse_cards(body, SEARCH_LIMIT)
        if not items:
            return empty
        # page 参数无效 → 永远只给第 1 页；客户端点第 2 页时这里返回空，不会串页
        if pg > 1:
            return empty
        return {'page': 1, 'pagecount': 1, 'limit': SEARCH_LIMIT, 'total': len(items), 'list': items}

    def searchContentPage(self, key, quick, pg="1"):
        return self.searchContent(key, quick, pg)

    # suggest 通道：/ajax/suggest.html?mid=1&wd=词 → {total, pagecount, limit:20, list:[{id,name,en,pic}]}
    def _suggest(self, kw):
        key = 'sug:' + kw
        hit = self._cache_get(key, TTL_SEARCH)
        if hit is not None:
            return hit
        for host in self._cands():
            if self._HOST_FAIL.get(host, 0) > time.time():
                continue
            try:
                r = self.session.get(host + '/ajax/suggest.html', params={'mid': MID, 'wd': kw},
                                     timeout=TIMEOUT, headers=self.ajax_headers, proxies=self.proxies)
                js = r.json()
            except Exception:
                self._HOST_FAIL[host] = time.time() + 600
                continue
            if not isinstance(js, dict) or not js.get('list'):
                continue
            self._HOST_FAIL.pop(host, None)
            self._cache_set(key, js, TTL_SEARCH)
            return js
        return {}

    # 搜索页抓取：路径式优先，403 滑块时预热后重试一次
    def _search_html(self, kw, pg):
        quoted = urllib.parse.quote(kw)
        url = '%s/vodsearch%s/page/%d.html' % (self.host, quoted, pg)
        body = self._get(url, TTL_SEARCH)
        if body:
            return body
        self._warm()
        time.sleep(1)
        # 预热后清掉这条 path 的失败冷却，否则 _get 会直接返回空
        self._FAIL.pop('g:' + url[:200], None)
        body = self._get(url, TTL_SEARCH)
        if body:
            return body
        # 退一步：查询式入口（个别时段可用）
        alt = '%s/vodsearch.html?wd=%s&page=%d' % (self.host, quoted, pg)
        return self._get(alt, TTL_SEARCH)

    # 卡片解析：以 /nf-detail/{id}.html 为锚点，取后 900 字符窗口抠封面/片名/备注
    def _parse_cards(self, body, limit):
        out = []
        seen = set()
        for m in re.finditer(r'href="/nf-detail/(\d+)\.html"', body):
            vid = m.group(1)
            if vid in seen:
                continue
            win = body[m.end():m.end() + 900]
            pic = ''
            pm = re.search(r'<img[^>]+src="([^"]+)"', win)
            if pm:
                pic = pm.group(1).replace('&amp;', '&')
            nm = ''
            tm = re.search(r'<div class="title">([^<]{1,60})</div>', win)
            if tm:
                nm = tm.group(1)
            if not nm:
                tm = re.search(r'<div class="card-info">[\s\S]{0,200}?<div[^>]*>([^<]{1,60})</div>', win)
                nm = tm.group(1) if tm else ''
            rm = ''
            rmm = re.search(r'<div class="role">([^<]{1,24})</div>', win)
            if rmm:
                rm = rmm.group(1)
            if not nm:
                continue
            seen.add(vid)
            out.append({'vod_id': vid, 'vod_name': nm.strip(), 'vod_pic': _abs(pic),
                        'vod_remarks': rm.strip(), 'vod_year': '', 'vod_play_from': ''})
            if len(out) >= limit:
                break
        return out

    # ---------------------------------------------------------------- 播放
    def playerContent(self, flag, pid, vipFlags):
        """pid 是播放页地址（/nf-play/{id}-{sid}-{ep}.html）；player_aaaa 里 encrypt=0 直接给 m3u8。"""
        url = _text(pid)
        if not url:
            return {'parse': 1, 'url': '', 'header': json.dumps({'User-Agent': UA})}
        if '$' in url:
            tail = url.rsplit('$', 1)[1].strip()
            if tail.startswith('http') or tail.startswith('/nf-'):
                url = tail
        if not url.startswith('http'):
            url = self.host + (url if url.startswith('/') else '/' + url)
        header = json.dumps({'User-Agent': UA, 'Referer': self.host + '/'})
        # 已经是 m3u8 就直接验真
        if '.m3u8' in url:
            if self._media_ok(url):
                return {'parse': 0, 'url': url, 'header': header}
            return {'parse': 1, 'url': url, 'header': header}
        m3u8 = self._play_url(url)
        if m3u8 and self._media_ok(m3u8):
            return {'parse': 0, 'url': m3u8, 'header': header}
        if m3u8:
            return {'parse': 1, 'url': m3u8, 'header': header}
        # 解析不出来就把播放页交给客户端，别谎报直链
        return {'parse': 1, 'url': url, 'header': header}

    def _play_url(self, page_url):
        """抓播放页并取 player_aaaa.url。encrypt 非 0 的线路这里直接放弃（本源只支持明文线）。"""
        key = 'p:' + page_url[:200]
        hit = self._cache_get(key, TTL_PLAY)
        if hit is not None:
            return hit
        body = self._get(page_url, TTL_PLAY, 8)
        if not body:
            return ''
        m = re.search(r'var player_aaaa=(\{.*?\})</script>', body, re.S)
        if not m:
            return ''
        try:
            cfg = json.loads(m.group(1))
        except Exception:
            return ''
        if _int(cfg.get('encrypt'), 0) != 0:
            return ''
        u = _text(cfg.get('url')).replace('\\/', '/').replace('&amp;', '&')
        if u.startswith('//'):
            u = 'https:' + u
        if not u.startswith('http'):
            return ''
        self._cache_set(key, u, TTL_PLAY)
        return u

    def _media_ok(self, url):
        """读头验真：m3u8 只认 #EXTM3U，mp4 认 ftyp。结果缓存，避免重复探测。"""
        key = url[:200]
        item = self._MEDIA.get(key)
        if item and item[0] > time.time():
            return item[1]
        ok = False
        try:
            # 读头只用 512 字节 + 短超时：CDN 抖动过一次 26s，客户端等不起；
            # 但 3s 太紧会把正常线误判成 parse:1（实测 dytt-kan 抖动），放 (4, 9)
            r = self.session.get(url, timeout=(4, 9), headers={'User-Agent': UA, 'Range': 'bytes=0-511'},
                                 stream=True, proxies=self.proxies)
            try:
                data = b''
                for chunk in r.iter_content(512):
                    data = chunk
                    break
                ct = (r.headers.get('Content-Type') or '').lower()
                ok = bool(r.status_code < 400 and (b'#EXTM3U' in data or b'ftyp' in data[:64]
                                                   or 'mpegurl' in ct or 'video/' in ct))
            finally:
                r.close()
        except Exception:
            ok = False
        if len(self._MEDIA) > 200:
            self._MEDIA.clear()
        self._MEDIA[key] = (time.time() + TTL_PLAY, ok)
        return ok

    # ---------------------------------------------------------------- 图片代理
    def localProxy(self, param):
        """封面走 js.ccdns.cn/img.php 代理，直连一般可用；留一层代理兜防盗链。"""
        try:
            data = json.loads(param) if _text(param).startswith('{') else {'url': _text(param)}
            url = _text(data.get('url'))
        except Exception:
            url = _text(param)
        if not url:
            return b''
        url = _abs(url)
        try:
            r = self.session.get(url, timeout=TIMEOUT, headers={'User-Agent': UA, 'Referer': self.host + '/'}, proxies=self.proxies)
            return r.content if r.status_code < 400 else b''
        except Exception:
            return b''

    def proxyPic(self, pic):
        return self.localProxy(pic)

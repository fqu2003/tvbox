# -*- coding: utf-8 -*-
"""
百家讲坛 Pobox 听书插件（纯标准库实现）
站点域名: https://tv.cctv.com/lm/bjjt/index.shtml
解析方式: 央视网栏目接口 NewVideo/getVideoListByColumn（按年份取节目单）、
          getVideoCalendarByTopicId（年份列表），按标题里的期数把节目归成系列；
          播放用 getHttpVideoInfo 取 HLS（书源同款），是视频声音不是独立音频。
已知限制: 节目单首次加载要按年请求，搜索会遍历各年，较慢；有版权限制时无 HLS，
          退回 parse:1 嗅探；跨年连续系列已按书源逻辑接上下一年前几期。
"""
import re
import json
import time
import gzip
import random
import datetime
import urllib.parse
import urllib.request

try:
    from base.spider import Spider as BaseSpider
except Exception:
    class BaseSpider(object):
        pass

# @header({"searchable":1,"filterable":0,"quickSearch":1,"title":"百家讲坛","lang":"py"})

SITE = "https://tv.cctv.com"
PAGE = SITE + "/lm/bjjt/index.shtml"
TOPIC = "TOPC1451557052519584"
API = "https://api.cntv.cn/"
FIRST_YEAR = 2009
OTHER = "_"

UA_DESKTOP = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36")
UA_PLAY = ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 "
           "(KHTML, like Gecko) Chrome/122.0.0.0 Mobile Safari/537.36")

DIGITS = {'零': 0, '〇': 0, '一': 1, '二': 2, '两': 2, '三': 3, '四': 4, '五': 5,
          '六': 6, '七': 7, '八': 8, '九': 9}
MARKS = [
    r'[（(]\s*([一二两三四五六七八九十百零〇\d]+)\s*[）)]',
    r'([①-⑳])',
    r'\s*第\s*(\d+)\s*[集讲期]',
    r'\s*(\d+)(?=\s|$)',
    r'[）)》\s](\d+)(?=[^\d\s讲年月日期集部季])',
]

_YEARS = {}
_YEAR_LIST = None


def _s(v):
    if v is None:
        return ""
    return v.decode("utf-8", "ignore") if isinstance(v, bytes) else str(v)


def _dig(obj, *keys):
    for k in keys:
        try:
            obj = obj[k]
        except Exception:
            return None
    return obj


def _int(v, default=0):
    m = re.search(r"(\d+)", _s(v))
    return int(m.group(1)) if m else default


def _this_year():
    return datetime.datetime.now().year


def _number(s):
    s = _s(s)
    if re.match(r"^\d+$", s):
        return int(s)
    if len(s) == 1 and '①' <= s <= '⑳':
        return ord(s) - 0x2460 + 1
    total = current = 0
    for c in s:
        if c == '百':
            total += (current or 1) * 100
            current = 0
        elif c == '十':
            total += (current or 1) * 10
            current = 0
        elif c in DIGITS:
            current = DIGITS[c]
        else:
            return 0
    return total + current


def _parse_title(raw):
    text = re.sub(r"\s+", " ", _s(raw)).strip()
    text = re.sub(r"^《百家讲坛》\s*", "", text)
    text = re.sub(r"^百家讲坛(经典)?\s+", "", text)
    text = re.sub(r"^\d{8}\s*", "", text).strip()
    result = {"text": text, "series": "", "number": 0, "name": text}
    if re.match(r"^\d{4}年|^（|^\(", text):
        return result
    best = None
    for k, pat in enumerate(MARKS):
        try:
            m = re.search(pat, text)
        except Exception:
            continue
        if not m:
            continue
        start = m.start() + 1 if k == 4 else m.start()
        if start > 0 and (best is None or start < best["start"]):
            best = {"start": start, "end": m.end(), "number": _number(m.group(1))}
    if best and best["number"] > 0:
        result["series"] = text[:best["start"]]
        result["number"] = best["number"]
        result["name"] = text[best["end"]:].strip()
    else:
        space = text.find(" ")
        if space >= 2:
            result["series"] = text[:space]
            result["name"] = text[space + 1:].strip()
    result["series"] = re.sub(r"[\s—\-–:：]+$", "", result["series"]).strip()
    if len(result["series"]) < 2:
        result["series"], result["number"], result["name"] = "", 0, text
    return result


def _key_of(series):
    return re.sub(r"[《》\s]", "", series)


def _minutes(length):
    m = re.match(r"^(\d+):(\d+):(\d+)$", _s(length))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else 0


class Spider(BaseSpider):

    def getName(self):
        return "百家讲坛"

    def getDependence(self):
        return []

    def init(self, extend=""):
        self.header = {"User-Agent": UA_PLAY, "Referer": SITE + "/"}

    def isVideoFormat(self, url):
        pass

    def manualVideoCheck(self):
        pass

    def destroy(self):
        pass

    # ---------- 网络 ----------
    def _http(self, url, timeout=20):
        req = urllib.request.Request(url, headers={
            "User-Agent": UA_DESKTOP, "Referer": PAGE, "Accept": "application/json"})
        last = None
        for i in range(3):
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    body = resp.read()
                    if resp.headers.get("Content-Encoding", "").lower() == "gzip":
                        body = gzip.decompress(body)
                return body.decode("utf-8-sig", "ignore")
            except Exception as e:
                last = e
                if i < 2:
                    time.sleep(0.4)
        raise last if last else Exception("network")

    def _json(self, url):
        try:
            return json.loads(self._http(url))
        except Exception:
            return None

    def _pic(self, url):
        url = _s(url).strip()
        if url.startswith("//"):
            url = "https:" + url
        if not url.startswith("http"):
            return ""
        nonce = "%d%d" % (int(time.time() * 1000), random.randint(10, 99))
        return url + "#r" + nonce + "@Referer=" + SITE

    # ---------- 节目单 ----------
    def _year_list(self):
        global _YEAR_LIST
        if _YEAR_LIST is not None:
            return _YEAR_LIST
        years = []
        try:
            obj = self._json(API + "newLanmu/getVideoCalendarByTopicId?id=%s&mode=2&tt=2&serviceId=tvcctv" % TOPIC)
            for y in (_dig(obj, "data", "list") or []):
                n = _int(y.get("date"))
                if n >= FIRST_YEAR:
                    years.append(n)
        except Exception:
            pass
        if not years:
            years = list(range(_this_year(), FIRST_YEAR - 1, -1))
        _YEAR_LIST = sorted(set(years), reverse=True)
        return _YEAR_LIST

    def _load_year(self, year):
        if year in _YEARS:
            return _YEARS[year]
        result, seen = [], set()
        base = API + "NewVideo/getVideoListByColumn?id=%s&n=100&sort=asc&d=%s&mode=0&serviceId=tvcctv&p=" % (TOPIC, year)
        for p in range(1, 11):
            obj = self._json(base + str(p))
            data = _dig(obj, "data") or {}
            rows = data.get("list") or []
            for v in rows:
                guid, title = _s(v.get("guid")), _s(v.get("title")).strip()
                if not guid or not title or guid in seen or title.startswith("[") or _minutes(v.get("length")) < 5:
                    continue
                seen.add(guid)
                brief = _s(v.get("brief"))
                brief = re.sub(r"（《百家讲坛》[^）]*）\s*$", "", brief)
                brief = re.sub(r"^本期节目主要内容：", "", brief)[:160]
                day = re.sub(r"-", "", _s(v.get("time"))[5:10])
                result.append([title, guid, day, _s(v.get("image")), brief])
            if len(rows) < 100 or p * 100 >= _int(data.get("total")):
                break
        _YEARS[year] = result
        return result

    def _series_of(self, year):
        mapping, order = {}, []
        for v in self._load_year(year):
            t = _parse_title(v[0])
            key = _key_of(t["series"]) if t["series"] else OTHER
            if key not in mapping:
                mapping[key] = {"key": key, "title": t["series"] or ("%d 年其他节目" % year), "episodes": []}
                order.append(key)
            mapping[key]["episodes"].append({"number": t["number"], "name": t["name"],
                                              "text": t["text"], "guid": v[1], "day": v[2],
                                              "image": v[3], "brief": v[4]})
        result = []
        other = mapping.get(OTHER) or {"key": OTHER, "title": "%d 年其他节目" % year, "episodes": []}
        for key in order:
            s = mapping[key]
            if key == OTHER:
                continue
            if len(s["episodes"]) < 2:
                for e in s["episodes"]:
                    e["number"] = 0
                    e["name"] = e["text"]
                    other["episodes"].append(e)
                continue
            numbered = all(e["number"] > 0 for e in s["episodes"])
            s["numbered"] = numbered
            if numbered:
                s["episodes"].sort(key=lambda e: e["number"])
            result.append(s)
        result.reverse()
        if other["episodes"]:
            result.append(other)
        return result

    @staticmethod
    def _continued(s):
        return bool(s.get("numbered") and s["episodes"][0]["number"] > 1 and
                    all(e["day"] <= "0228" for e in s["episodes"]))

    def _find_series(self, year, key):
        for s in self._series_of(year):
            if s["key"] == key:
                return s
        return None

    def _book(self, year, s):
        first = s["episodes"][0]
        return {
            "vod_id": PAGE + "?y=%d&s=%s" % (year, urllib.parse.quote(s["key"], safe="")),
            "vod_name": s["title"],
            "vod_pic": self._pic(first["image"]),
            "vod_content": "这一年里不成系列的单期节目。" if s["key"] == OTHER else first["brief"],
            "vod_remarks": "%d 年 · %d 讲" % (year, len(s["episodes"])),
        }

    # ---------- 首页 / 分类 ----------
    def homeContent(self, filter):
        cats = [{"type_id": "bjjt:%d" % y, "type_name": "%d 年" % y} for y in self._year_list()[:20]]
        return {"class": cats, "filters": {}}

    def homeVideoContent(self):
        try:
            return self.categoryContent("bjjt:%d" % _this_year(), "1", False, {})
        except Exception:
            return {"list": []}

    def categoryContent(self, tid, pg, filter, extend):
        try:
            m = re.match(r"bjjt:(\d{4})$", _s(tid))
            if not m:
                return {"list": [], "page": 1, "pagecount": 1, "limit": 20, "total": 0}
            year = int(m.group(1))
            books = [self._book(year, s) for s in self._series_of(year) if not self._continued(s)]
            return {"list": books, "page": 1, "pagecount": 1, "limit": len(books) or 20, "total": len(books)}
        except Exception:
            return {"list": [], "page": 1, "pagecount": 1, "limit": 20, "total": 0}

    # ---------- 搜索 ----------
    def searchContent(self, key, quick, pg="1"):
        try:
            words = [w for w in _s(key).strip().lower().split() if w]
            books = []
            for year in self._year_list()[:20]:
                try:
                    for s in self._series_of(year):
                        if s["key"] == OTHER or self._continued(s):
                            continue
                        hit = (all(w in s["title"].lower() for w in words) or
                               any(all(w in e["name"].lower() for w in words) for e in s["episodes"]))
                        if hit:
                            books.append(self._book(year, s))
                except Exception:
                    continue
            return {"list": books, "page": 1, "pagecount": 1}
        except Exception:
            return {"list": [], "page": 1, "pagecount": 1}

    # ---------- 详情 ----------
    def detailContent(self, ids):
        try:
            url = _s(ids[0]) if isinstance(ids, (list, tuple)) else _s(ids)
            m = re.search(r"[?&]y=(\d{4})&s=([^&#]+)", url)
            if not m:
                return {"list": []}
            year = int(m.group(1))
            key = urllib.parse.unquote(m.group(2))
            s = self._find_series(year, key)
            if not s:
                return {"list": []}
            episodes = list(s["episodes"])
            if s.get("numbered") and year < _this_year() and any(e["day"] >= "1201" for e in episodes):
                try:
                    nxt = self._find_series(year + 1, key)
                    if nxt and nxt.get("numbered"):
                        last = episodes[-1]["number"]
                        for e in nxt["episodes"]:
                            if e["number"] > last and e["day"] <= "0228":
                                episodes.append(e)
                except Exception:
                    pass
            eps = []
            for e in episodes:
                title = (("%d %s" % (e["number"], e["name"])).strip() if s.get("numbered") else e["name"])
                eps.append("%s$%s?guid=%s" % (title, PAGE, e["guid"]))
            if not eps:
                return {"list": []}
            book = self._book(year, s)
            book["vod_remarks"] = "%d 年 · %d 讲" % (year, len(eps))
            book["vod_play_from"] = "百家讲坛"
            book["vod_play_url"] = "#".join(eps)
            return {"list": [book]}
        except Exception:
            return {"list": []}

    # ---------- 播放 ----------
    def playerContent(self, flag, pid, vipFlags):
        page = _s(pid)
        try:
            m = re.search(r"[?&]guid=([0-9a-fA-F]+)", page)
            if not m:
                return {"parse": 1, "url": page, "header": {"User-Agent": UA_PLAY, "Referer": SITE + "/"}}
            obj = self._json("https://vdn.apps.cntv.cn/api/getHttpVideoInfo.do?pid=" + m.group(1))
            hls = _s(obj.get("hls_url") if obj else "")
            if hls.startswith("//"):
                hls = "https:" + hls
            if not hls.startswith("http"):
                return {"parse": 1, "url": page, "header": {"User-Agent": UA_PLAY, "Referer": SITE + "/"}}
            hls = urllib.parse.quote(hls, safe=":/?&=%")
            return {"parse": 0, "url": hls,
                    "header": {"User-Agent": UA_PLAY, "Referer": SITE + "/"}}
        except Exception:
            return {"parse": 1, "url": page, "header": {"User-Agent": UA_PLAY, "Referer": SITE + "/"}}

    def localProxy(self, param):
        return None

    def action(self, action):
        return None

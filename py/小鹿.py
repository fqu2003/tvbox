# coding: utf-8
# 站点：小鹿|4K（xlkk.tv，接口 https://jar.td866181.com:5010）
# 联调状态：分类/翻页/筛选/榜单/首页推荐/搜索/详情均真网实测通过；播放走站点 play_from_parsers 解析器，
# 直链 m3u8/mp4 返回 parse:0，需解析器的线路按其 jsonPlayUrl 二次取流。
import base64
import hashlib
import hmac
import json
import os
import re
import ssl
import time
import urllib.parse
import urllib.request

from base.spider import Spider as BaseSpider


class Spider(BaseSpider):
    XL_HOST = "https://jar.td866181.com:5010"
    XL_VER = "11000"
    XL_CH = "selfOperated"
    XL_SIGN = "a12f56de370c3882757939710bfc153a157353f27f5799f2d45f4e927f609823"
    XL_KEY = b"AD42F8897B035B7580E4FEF999857481"
    XL_IV = b"8866668865741258"
    XL_FLT = (("class", "类型"), ("area", "地区"), ("lang", "语言"), ("year", "年份"))

    def getName(self):
        return "小鹿"

    def getDependence(self):
        return []

    def setExtendInfo(self, extend):
        return None

    def init(self, extend=""):
        self.host = self.XL_HOST
        self.headers = {
            "User-Agent": "okhttp/4.12.0",
            "Accept": "application/json, text/plain, */*",
            "Connection": "close",
        }
        self.api_bases = [self.XL_HOST]
        self.vod_bases = [self.XL_HOST]
        self.rule_urls = []
        self._cfg_exp = 0
        self._cache = {}
        try:
            self._ctx = ssl.create_default_context()
            self._ctx.check_hostname = False
            self._ctx.verify_mode = ssl.CERT_NONE
        except Exception:
            self._ctx = None

    # ---------- 基础工具 ----------
    def _s(self, v):
        return "" if v is None else str(v)

    def _clean(self, v):
        return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", self._s(v))).strip()

    def _int(self, v, d=0):
        try:
            return int(str(v).strip())
        except Exception:
            return d

    def _pic(self, v):
        p = self._s(v).strip()
        return "https:" + p if p.startswith("//") else p

    def _uniq(self, arr):
        out = []
        for x in arr:
            t = self._s(x).strip().rstrip("/")
            if t and t not in out:
                out.append(t)
        return out

    def _req(self, url, timeout=20):
        last = None
        for _ in range(1):
            try:
                req = urllib.request.Request(url, headers=self.headers)
                with urllib.request.urlopen(req, timeout=timeout, context=self._ctx) as r:
                    return r.read().decode("utf-8", "ignore")
            except Exception as e:
                last = e
                time.sleep(0.2)
        raise last

    def _dec(self, raw):
        from Crypto.Cipher import AES
        data = base64.b64decode(self._s(raw).strip())
        pt = AES.new(self.XL_KEY, AES.MODE_CBC, self.XL_IV).decrypt(data)
        if pt:
            pad = pt[-1]
            if 0 < pad <= 16:
                pt = pt[:-pad]
        return pt.decode("utf-8", "ignore")

    def _jload(self, txt):
        s = self._s(txt).strip()
        if not s:
            return {}
        try:
            return json.loads(s)
        except Exception:
            pass
        try:
            s = self._dec(s).strip()
        except Exception:
            return {}
        if not s:
            return {}
        try:
            return json.loads(s)
        except Exception:
            try:
                obj, _ = json.JSONDecoder().raw_decode(s)
                return obj
            except Exception:
                return {}

    def _launch_qs(self):
        ts = int(time.time())
        nonce = os.urandom(16).hex()
        base = "v1|%s|%s|%s|%d|%s" % (self.XL_VER, self.XL_CH, self.XL_SIGN, ts, nonce)
        sig = hmac.new(self.XL_KEY, base.encode("utf-8"), hashlib.sha256).hexdigest()
        return urllib.parse.urlencode({
            "version": self.XL_VER,
            "channel": self.XL_CH,
            "sign": self.XL_SIGN,
            "ts": ts,
            "nonce": nonce,
            "sig": sig,
        })

    def _rule(self):
        for u in self.rule_urls:
            try:
                d = self._jload(self._req(u, 12))
                rows = d.get("data") if isinstance(d, dict) else None
                if not isinstance(rows, list):
                    continue
                for n in rows:
                    if not isinstance(n, dict) or self._s(n.get("ruleType")) != "1":
                        continue
                    code = self._s(n.get("jsCode") or n.get("code"))
                    m = re.search(r"\bHOST\s*=\s*['\"]([^'\"]+)", code)
                    if m:
                        self.vod_bases = self._uniq([m.group(1)] + self.vod_bases)
                        return
            except Exception:
                continue

    def _refresh(self):
        ok = False
        for b in self._uniq(self.api_bases + [self.XL_HOST]):
            try:
                d = self._jload(self._req(b + "/app-config/launch/json?" + self._launch_qs(), 15))
                if not isinstance(d, dict) or self._int(d.get("code"), -1) != 0:
                    continue
                data = d.get("data")
                if not isinstance(data, dict) or not data.get("access_granted"):
                    continue
                bu = self._s(data.get("base_url") or b).strip().rstrip("/")
                self.api_bases = self._uniq([bu, b] + self.api_bases)
                self.vod_bases = self._uniq([bu, b] + self.vod_bases)
                self.rule_urls = self._uniq([data.get("rule_url") or "", data.get("rule_url_backup") or ""])
                self._rule()
                ok = True
                break
            except Exception:
                continue
        self._cfg_exp = time.time() + (21600 if ok else 300)
        return ok

    def _ensure(self):
        if time.time() >= self._cfg_exp:
            self._refresh()

    def _api(self, path, params=None):
        self._ensure()
        is_vod = path.startswith("/vod/")
        bases = self._uniq((self.vod_bases if is_vod else self.api_bases) + [self.XL_HOST])
        q = ""
        if params:
            q = "?" + urllib.parse.urlencode([(k, self._s(v)) for k, v in params.items()])
        err = None
        for b in bases:
            try:
                return self._jload(self._req(b + path + q))
            except Exception as e:
                err = e
        if err:
            raise err
        return {}

    def _cache_get(self, key):
        it = self._cache.get(key)
        if it and it[0] > time.time():
            return it[1]
        self._cache.pop(key, None)
        return None

    def _cache_set(self, key, val, ttl):
        if len(self._cache) > 192:
            self._cache.clear()
        self._cache[key] = (time.time() + ttl, val)

    def _cached(self, key, path, params, ttl):
        v = self._cache_get(key)
        if v is not None:
            return v
        v = self._api(path, params)
        self._cache_set(key, v, ttl)
        return v

    def _rows(self, obj):
        if isinstance(obj, list):
            return obj
        if isinstance(obj, dict):
            for k in ("list", "data", "records"):
                if isinstance(obj.get(k), list):
                    return obj[k]
            return []
        return []

    def _short(self, t):
        r = {
            "vod_id": self._s(t.get("vod_id") if t.get("vod_id") is not None else t.get("id")),
            "vod_name": self._clean(t.get("vod_name") or t.get("title")),
            "vod_pic": self._pic(t.get("vod_pic") or t.get("vod_pic_thumb") or t.get("pic")),
            "vod_remarks": self._clean(t.get("vod_remarks") or t.get("overlay_2") or t.get("overlay_3")),
        }
        if t.get("type_id") not in (None, ""):
            r["type_id"] = t.get("type_id")
        if t.get("type_name"):
            r["type_name"] = self._s(t.get("type_name"))
        return r

    def _nav_rows(self):
        d = self._cached("home:nav", "/tb-home-tag-model/select", None, 1800)
        rows = d.get("list") or d.get("data") if isinstance(d, dict) else []
        out = []
        for t in rows or []:
            if not isinstance(t, dict):
                continue
            en = 1 if t.get("enabled") is None else self._int(t.get("enabled"), 1)
            if en == 1:
                out.append(t)
        out.sort(key=lambda x: self._int(x.get("position"), 999))
        return out

    def _flt_rows(self):
        d = self._cached("home:filters", "/filter/nav", None, 1800)
        rows = d.get("list") or d.get("data") if isinstance(d, dict) else []
        return [x for x in (rows or []) if isinstance(x, dict)]

    def _detail_info(self, vid):
        key = "detail:" + self._s(vid)
        hit = self._cache_get(key)
        if hit is not None:
            return hit
        v = self._s(vid).strip()
        d = self._jload(self._req(v, 20)) if "://" in v else self._api("/vod/play", {"id": v})
        arr = self._rows(d.get("list") if isinstance(d, dict) and d.get("list") is not None else (d.get("data") if isinstance(d, dict) else None))
        if not arr or not isinstance(arr[0], dict):
            raise ValueError("empty detail")
        self._cache_set(key, arr[0], 1800)
        return arr[0]

    # ---------- 六个方法 ----------
    def homeContent(self, filter):
        classes = []
        filters = {}
        seen = set()
        try:
            rows = self._flt_rows()
        except Exception:
            rows = []
        try:
            nav = self._nav_rows()
        except Exception:
            nav = []
        by_id = {}
        for r in rows:
            by_id[self._s(r.get("type_id")).strip()] = r
        for t in nav:
            tid = self._s(t.get("type_id")).strip()
            name = self._clean(t.get("type_name"))
            if not tid or not name or "主页" in name:
                continue
            if self._int(t.get("embed_web"), 0) == 1:
                continue
            if tid in seen:
                continue
            if rows and tid not in by_id:
                continue
            f = by_id.get(tid) or {}
            classes.append({"type_id": tid, "type_name": self._clean(f.get("type_name")) or name})
            seen.add(tid)
        for t in rows:
            tid = self._s(t.get("type_id")).strip()
            name = self._clean(t.get("type_name"))
            if tid and name and tid not in seen:
                classes.append({"type_id": tid, "type_name": name})
                seen.add(tid)
            ext = t.get("type_extend")
            ext = ext if isinstance(ext, dict) else {}
            opts = []
            for k, label in self.XL_FLT:
                vals = [v.strip() for v in self._s(ext.get(k)).split(",") if v.strip()]
                if vals:
                    opts.append({"key": k, "name": label,
                                 "value": [{"n": "全部", "v": ""}] + [{"n": v, "v": v} for v in vals]})
            if tid and opts:
                filters[tid] = opts
        return {"class": classes, "filters": filters, "list": []}

    def homeVideoContent(self):
        try:
            d = self._cached("home:recommend", "/film-recommend-model/select", None, 600)
            rows = d.get("data") or d.get("list") if isinstance(d, dict) else []
            if not isinstance(rows, list):
                rows = self._rows(rows)
            return {"list": [self._short(x) for x in rows if isinstance(x, dict)]}
        except Exception:
            return {"list": []}

    def categoryContent(self, tid, pg, filter, extend):
        page = max(1, self._int(pg, 1))
        params = {"tid": self._s(tid), "pg": str(page)}
        try:
            ext = extend if isinstance(extend, dict) else {}
            for k, _ in self.XL_FLT:
                v = self._s(ext.get(k)).strip()
                if v and v != "全部":
                    params[k] = v
        except Exception:
            pass
        try:
            d = self._api("/filter/qjvideo", params)
        except Exception:
            return {"list": [], "page": page, "pagecount": page, "limit": 24, "total": 0}
        items = d.get("list") if isinstance(d, dict) else []
        if not isinstance(items, list):
            items = self._rows(items)
        return {
            "list": [self._short(x) for x in items if isinstance(x, dict)],
            "page": self._int(d.get("page") if isinstance(d, dict) else page, page),
            "pagecount": self._int(d.get("pagecount") if isinstance(d, dict) else page, page),
            "limit": self._int(d.get("limit") if isinstance(d, dict) else 24, 24),
            "total": self._int(d.get("total") if isinstance(d, dict) else 0, 0),
        }

    def detailContent(self, ids):
        out = []
        try:
            vids = ids if isinstance(ids, list) else [ids]
            for v in vids:
                vid = self._s(v).strip()
                if not vid:
                    continue
                try:
                    info = self._detail_info(vid)
                except Exception:
                    continue
                names = self._s(info.get("vod_play_from")).split("$$$")
                urls = self._s(info.get("vod_play_url")).split("$$$")
                groups = []
                for i, nm in enumerate(names):
                    url_blob = urls[i] if i < len(urls) else ""
                    eps = []
                    for seg in url_blob.split("#"):
                        if not seg:
                            continue
                        if "$" in seg:
                            p = seg.index("$")
                            ep = self._clean(seg[:p]) or "播放"
                            u = seg[p + 1:]
                        else:
                            ep = "播放"
                            u = seg
                        if u:
                            eps.append(ep + "$" + vid + "@" + u)
                    if eps:
                        groups.append((self._clean(nm) or ("线路" + str(i + 1)), "#".join(eps)))
                groups.sort(key=lambda g: 0 if g[0] == "自建4K" else (1 if g[0] == "自建4K3" else 2))
                out.append({
                    "vod_id": vid,
                    "vod_name": self._clean(info.get("vod_name")),
                    "vod_pic": self._pic(info.get("vod_pic") or info.get("vod_pic_thumb")),
                    "vod_remarks": self._clean(info.get("vod_remarks")),
                    "vod_year": self._s(info.get("vod_year")),
                    "vod_area": self._s(info.get("vod_area")),
                    "vod_class": self._s(info.get("vod_class") or info.get("vod_type")),
                    "vod_actor": self._s(info.get("vod_actor")),
                    "vod_director": self._s(info.get("vod_director")),
                    "vod_content": self._clean(info.get("vod_content") or info.get("vod_blurb")),
                    "type_name": self._s(info.get("type_name")),
                    "vod_play_from": "$$$".join([g[0] for g in groups]),
                    "vod_play_url": "$$$".join([g[1] for g in groups]),
                })
        except Exception:
            return {"list": out}
        return {"list": out}

    def searchContent(self, key, quick, pg="1"):
        wd = self._s(key).strip()
        page = self._int(pg, 1)
        empty = {"page": 1, "pagecount": 1, "limit": 24, "total": 0, "list": []}
        if not wd or page > 1:
            return empty
        try:
            d = self._cached("search:" + wd, "/vod/search", {"wd": wd}, 300)
            rows = d.get("data") if isinstance(d, dict) and d.get("data") is not None else (
                d.get("list") if isinstance(d, dict) else None)
            if not isinstance(rows, list):
                rows = self._rows(rows)
            items = [self._short(x) for x in rows if isinstance(x, dict)]
            return {"page": 1, "pagecount": 1, "limit": len(items) or 24, "total": len(items), "list": items}
        except Exception:
            return empty

    def _direct(self, url):
        u = self._s(url).lower()
        return bool(re.search(r"\.(?:m3u8|mp4)(?:$|\?)", u)) or "mime_type=video_mp4" in u

    def _parsers(self, info, flag):
        names = self._s(info.get("vod_play_from")).split("$$$")
        ps = info.get("play_from_parsers")
        if ps is None:
            ps = []
        if not isinstance(ps, list):
            ps = self._rows(ps)
        want = self._clean(flag)
        for i, nm in enumerate(names):
            if self._clean(nm) == want and i < len(ps):
                v = ps[i]
                return v if isinstance(v, list) else []
        return []

    def _path(self, obj, path):
        cur = obj
        for seg in self._s(path or "url").split("."):
            if isinstance(cur, dict):
                cur = cur.get(seg)
            else:
                return ""
        return self._s(cur).strip()

    def playerContent(self, flag, id, vipFlags):
        hdr = {"User-Agent": "okhttp/4.12.0"}
        s = self._s(id)
        vid = ""
        url = s
        if "@" in s:
            a, b = s.split("@", 1)
            if a.isdigit() and b:
                vid, url = a, b
        url = url.strip()
        if not url:
            return {"parse": 0, "url": "", "header": hdr}
        if re.match(r"(?i)^https?://", url) and self._direct(url):
            return {"parse": 0, "url": url, "header": hdr}
        parsers = []
        if vid:
            try:
                parsers = self._parsers(self._detail_info(vid), flag)
            except Exception:
                parsers = []
        if not parsers:
            return {"parse": 1 if re.match(r"(?i)^https?://", url) else 0, "url": url, "header": hdr}
        quoted = urllib.parse.quote(url, safe="")
        for h in parsers:
            if not isinstance(h, dict) or not h.get("url"):
                continue
            try:
                pu = self._s(h.get("url"))
                target = pu.replace("{url}", quoted) if "{url}" in pu else pu + quoted
                if self._s(h.get("type") or "json").lower() != "json":
                    return {"parse": 1, "url": target, "header": hdr}
                ph = h.get("header") or h.get("headers") or {}
                data = None
                for attempt in range(2):
                    try:
                        data = self._jload(self._req(target, 20))
                        break
                    except Exception:
                        if attempt == 0:
                            time.sleep(0.2)
                if not isinstance(data, dict):
                    continue
                m = self._s(self._path(data, h.get("jsonPlayUrl") or "url")).strip()
                if m.startswith("//"):
                    m = "https:" + m
                elif m and not re.match(r"(?i)^https?://", m):
                    m = urllib.parse.urljoin(target, m)
                if re.match(r"(?i)^https?://", m):
                    return {"parse": 0, "url": m, "header": hdr}
            except Exception:
                continue
        return {"parse": 1 if re.match(r"(?i)^https?://", url) else 0, "url": url, "header": hdr}

#!/usr/bin/env python3
"""Genera epg-extra.json: guida TV dei canali di extra.json, dalla guida XMLTV pubblica di epgshare01.

Stesso formato di epg.json: {"updated": epoch, "ch": {"numero": [[inizio, fine, titolo], ...]}}.
Copre solo i canali che epgshare01 conosce (abbinati per nome); per la maggior parte dei locali non
esiste una guida pubblica. Uso: python3 tools/epg_extra.py   (dalla cartella del repo)
"""
import gzip
import json
import re
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime

XMLTV = "https://epgshare01.online/epgshare01/epg_ripper_IT1.xml.gz"


def norm(s):
    # "Motor.Trend.HD..419.it" e "Motor Trend" -> "motortrend"
    s = s.lower()
    s = re.sub(r"\.it$", "", s)
    s = re.sub(r"\.\.\d+", " ", s)
    s = re.sub(r"[\s.]+(hd|sd)\b", " ", s)
    s = re.sub(r"\s+(hd|sd)$", "", s)
    return re.sub(r"[^a-z0-9]", "", s)


def epoch(t):
    return int(datetime.strptime(t, "%Y%m%d%H%M%S %z").timestamp())


def main():
    extra = json.load(open("extra.json", encoding="utf-8"))["channels"]
    req = urllib.request.Request(XMLTV, headers={"User-Agent": "Mozilla/5.0"})
    root = ET.fromstring(gzip.decompress(urllib.request.urlopen(req, timeout=120).read()))

    # più id possono indicare lo stesso canale ("Motor.Trend.it", "Motor.Trend.HD..419.it"): li tengo tutti
    nums = {norm(c[1]): str(c[0]) for c in extra}
    want = {ch.get("id"): nums[norm(ch.get("id"))] for ch in root.iter("channel") if norm(ch.get("id")) in nums}

    now, out = time.time(), {}
    for p in root.iter("programme"):
        num = want.get(p.get("channel"))
        if not num:
            continue
        start, stop = epoch(p.get("start")), epoch(p.get("stop"))
        if stop < now - 3 * 3600 or start > now + 40 * 3600:  # come epg.json: da poco fa a domani
            continue
        title = (p.findtext("title") or "").strip()
        if title:
            out.setdefault(num, []).append([start, stop, title])
    for n, l in out.items():
        l.sort()
        out[n] = [p for i, p in enumerate(l) if i == 0 or p[0] >= l[i - 1][1]]  # doppioni da id diversi

    with open("epg-extra.json", "w", encoding="utf-8") as f:
        json.dump({"updated": int(now), "ch": out}, f, ensure_ascii=False, separators=(",", ":"))
    names = {str(c[0]): c[1] for c in extra}
    print("epg-extra.json:", len(out), "canali:", ", ".join(names[n] for n in sorted(out, key=int)))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Genera extra.json: canali aggiuntivi (nazionali in chiaro mancanti, locali e altri gratuiti).

Fonti: tvita.m3u (maginetweb-arch) e la playlist Italia di iptv-org. Tiene solo i flussi che un browser
può riprodurre dalla pagina: risposta 200, playlist HLS/DASH valida, CORS aperto (per l'HLS anche su un segmento),
https, senza DRM. Pluto TV è escluso: concede il CORS solo a pluto.tv e le liste lo raggiungono tramite jmp2.uk, di terzi.
I numeri già assegnati in extra.json restano gli stessi (i preferiti sono salvati per numero).

Uso: python3 tools/extra.py      (dalla cartella del repo; serve un IP italiano per i canali geobloccati)
"""
import concurrent.futures as cf
import json
import os
import re
import time
import urllib.parse
import urllib.request

SOURCES = [("tvita", "https://maginetweb-arch.github.io/tileoplayer/tvita.m3u"),
           ("iptv-org", "https://iptv-org.github.io/iptv/countries/it.m3u")]
TVL = "https://raw.githubusercontent.com/maginetweb-arch/TVITALIA/main/TVL/"
ORIGIN = "https://simonegalati21.github.io"
UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Mobile Safari/537.36"

# nazionali in chiaro: (numero, nome, gruppo, logo TVITALIA, regex sul nome nelle liste)
# numeri del digitale terrestre dove li conosco con certezza, altrimenti dal 100 in su
NATIONAL = [
    (26, "Cielo", "altri", "cielo", r"^cielo$"),
    (41, "K2", "wbd", "k2", r"^k2$"),
    (44, "Frisbee", "wbd", "frisbee", r"^frisbee$"),
    (50, "Sky TG24", "altri", "skytg24", r"^sky ?tg ?24$"),
    (59, "Motor Trend", "wbd", "motortrend", r"^(discovery turbo|motor ?trend)$"),
    (101, "7 Gold", "altri", "7gold", r"^7 ?gold$"),
    (102, "Rete Mia", "altri", "retemia", r"^rete ?mia$"),
    (103, "Euro TV", "altri", "eurotv", r"^euro ?tv$"),
    (104, "Iunior TV", "altri", "iuniortv", r"^iunior ?tv$"),
    (105, "Sole 24 Ore TV", "altri", "", r"^sole ?24 ?ore ?tv$"),
    (106, "Camera dei Deputati", "altri", "", r"^camera dei deputati$"),
    (107, "Senato TV", "altri", "", r"^senato tv$"),
    (108, "Telepace", "altri", "", r"^telepace 1$"),
    (109, "Padre Pio TV", "altri", "padrepiotv", r"^padre pio tv$"),
    (110, "San Marino RTV", "altri", "rtvsanmarino", r"^san marino rtv$"),
    (111, "Kiss Kiss TV", "altri", "radiokisskisstv", r"^kiss kiss tv$"),
    (112, "m2o TV", "altri", "radiom2otv", r"^m2o tv$"),
    (113, "Radio Capital TiVu", "altri", "radiocapitaltv", r"^radio capital tivu$"),
    (114, "RDS Social TV", "altri", "rdssocialtv", r"^rds social tv$"),
    (115, "Radiofreccia", "altri", "radiofrecciatv", r"^radiofreccia$"),
    (116, "Radio Zeta", "altri", "radiozetatv", r"^radio zeta$"),
    (117, "Radio Norba TV", "altri", "radionorba", r"^radio norba tv$"),
]
# già in index.html (nomi normalizzati)
OURS = set("""rai1 rai2 rai3 rete4 canale5 italia1 la7 tv8 nove 20mediaset 20 rai4 iris rai5 raimovie raipremium twentyseven
27twentyseven tv2000 la7cinema la7d la5 realtime foodnetwork cine34 focus rtl1025 rtl1025tv warnertv giallo topcrime boing raigulp
raiyoyo cartoonito super rainews24 italia2 tgcom24 dmax raistoria mediasetextra hgtv raiscuola raisport sportitalia supertennis
deejaytv radioitaliatv hgtvhomegarden""".split())
# CDN di operatori terzi che ritrasmettono canali di altri (non sono flussi delle emittenti) e redirect di terzi
RESTREAM = re.compile(r"cdn-redge\.media|d3k8wzt41aflvx\.cloudfront\.net|jmp2\.uk|pluto\.tv")
# canali a pagamento in Italia, anche se una lista pubblica ne ha l'indirizzo
PAY = re.compile(r"eurosport|discovery channel|^discovery tv$|comedy central|nick|cartoon network|boomerang|dea (kids|junior)|"
                 r"^sky (?!tg ?24$)|inter tv|milan tv|mtv|\((germany|netherlands|austria|switzerland|france|spain|uk)\)", re.I)


def clean(name):
    name = re.sub(r"\s*\((\d+p|italy)\)|\s*\[[^\]]*\]", "", name, flags=re.I)
    return re.sub(r"^pluto (?!tv)", "Pluto TV ", name.strip(), flags=re.I)  # "Pluto Film TV" di tvita = "Pluto TV ..."


def norm(name):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\s+hd$", "", clean(name).lower()))  # "Canale 5 HD" = Canale 5


def parse(text, src):
    out, cur, opts = [], None, ""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#EXTINF"):
            logo, group = re.search(r'tvg-logo="([^"]*)"', line), re.search(r'group-title="([^"]*)"', line)
            tid = re.search(r'tvg-id="([^"@]*)', line)
            cur, opts = {"name": clean(line.rsplit(",", 1)[-1]), "logo": logo.group(1) if logo else "",
                         "id": tid.group(1) if tid else "", "src": src}, ""
            if group and group.group(1).lower() == "radio":  # in tvita sono radio solo audio
                cur = None
        elif line.startswith("#") and cur:
            opts += line
        elif line and cur:
            # #KODIPROP = DRM; user-agent/referrer obbligatori non si possono impostare da una pagina web
            if "KODIPROP" not in opts and "referrer" not in opts.lower() and line.startswith("https://") and not RESTREAM.search(line):
                cur["url"] = line
                out.append(cur)
            cur = None
    return out


def get(url, origin=None, limit=None):
    h = {"User-Agent": UA}
    if origin:
        h["Origin"] = origin
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=15) as r:
        return r.status, r.headers.get("Access-Control-Allow-Origin"), r.read(limit).decode("utf-8", "replace"), r.geturl()


def first_uri(body, base):
    line = next((l.strip() for l in body.splitlines() if l.strip() and not l.startswith("#")), None)
    return urllib.parse.urljoin(base, line) if line else None


def playable(url):
    try:
        st, acao, body, final = get(url, ORIGIN, 20000)
        if not (st == 200 and acao and ("#EXTM3U" in body or "<MPD" in body)
                and "ContentProtection" not in body and "SAMPLE-AES" not in body):
            return False
        if "<MPD" in body:
            return True
        # HLS: master -> prima qualità -> primo segmento, tutti con CORS (K2 e Frisbee rispondevano 403 solo sui segmenti)
        if "#EXT-X-STREAM-INF" in body:
            st, acao, body, final = get(first_uri(body, final), ORIGIN, 20000)
            if not (st == 200 and acao) or "SAMPLE-AES" in body:
                return False
        seg = first_uri(body, final)
        st, acao, _, _ = get(seg, ORIGIN, 2048)
        return st == 200 and bool(acao)
    except Exception:
        return False


def main():
    prev = {}
    if os.path.exists("extra.json"):
        prev = {norm(c[1]): c[0] for c in json.load(open("extra.json", encoding="utf-8"))["channels"]}

    # loghi di iptv-org per id canale (le playlist spesso non li indicano): preferisco quelli in uso, png o svg
    logos = {}
    for l in json.loads(get("https://iptv-org.github.io/api/logos.json")[2]):
        if l.get("format") in ("PNG", "SVG") and l.get("url", "").startswith("https://") and (l["in_use"] or l["channel"] not in logos):
            logos[l["channel"]] = l["url"]

    cands = {}  # nome normalizzato -> canale
    for src, url in SOURCES:
        for e in parse(get(url)[2], src):
            k = norm(e["name"])
            if k in OURS or PAY.search(e["name"]) or k.startswith("plutotv"):
                continue
            c = cands.setdefault(k, {"name": e["name"], "logo": "", "urls": []})
            if e["url"] not in c["urls"]:
                c["urls"].append(e["url"])
            c["logo"] = c["logo"] or e["logo"] or logos.get(e["id"], "")

    with cf.ThreadPoolExecutor(16) as ex:
        ok = dict(zip([(k, u) for k, c in cands.items() for u in c["urls"]],
                      ex.map(playable, [u for c in cands.values() for u in c["urls"]])))

    channels, used = [], set()
    for num, name, group, logo, rx in NATIONAL:
        for k, c in cands.items():
            if re.search(rx, c["name"], re.I):
                urls = [u for u in c["urls"] if ok[(k, u)]]
                if urls:
                    channels.append([num, name, group, urls, "", TVL + logo + ".png" if logo else c["logo"]])
                used.add(k)
    taken = {c[0] for c in channels} | set(prev.values())
    nxt = {"locali": 500}
    for k, c in sorted(cands.items(), key=lambda kv: kv[1]["name"].lower()):
        urls = [u for u in c["urls"] if ok[(k, u)]]
        if k in used or not urls:
            continue
        group = "locali"
        num = prev.get(k)
        if num is None:
            while nxt[group] in taken:
                nxt[group] += 1
            num = nxt[group]
            taken.add(num)
        channels.append([num, c["name"], group, urls, "", c["logo"]])

    channels.sort(key=lambda c: c[0])
    with open("extra.json", "w", encoding="utf-8") as f:
        json.dump({"updated": int(time.time()), "channels": channels}, f, ensure_ascii=False, separators=(",", ":"))
    by = {}
    for c in channels:
        by[c[2]] = by.get(c[2], 0) + 1
    print("extra.json:", len(channels), "canali", by)
    missing = [n for n, *_ in NATIONAL if n not in {c[0] for c in channels}]
    if missing:
        print("nazionali senza un flusso valido:", missing)


if __name__ == "__main__":
    main()

"""Paydos reklam aracı (Marketing API). Jetonu ve reklam hesabı numarasını asla yazdırmaz.
İstek: yayin/reklam_iste.txt ilk satırı -> islem: sina | taslak | ac | durdur | rapor
  sina   : jeton, izinler, reklam hesabı ve reel izlenme verisini okur (hiçbir şey oluşturmaz)
  taslak : PLAN'daki her reel için DURAKLATILMIŞ kampanya + reklam seti + reklam kurar (para harcamaz)
  ac     : taslakları GUN gün için yayına alır (yalnızca sahibin onayıyla istenir)
  durdur : hepsini duraklatır
  rapor  : reklam sonuçlarını okur
Sonuç: yayin/reklam_sonuc.json (kimlikler ve durumlar; bütçe ve hesap numarası yazılmaz)."""
import json, os, re, datetime as dt, urllib.request, urllib.parse, urllib.error

API = "https://graph.facebook.com/v25.0"
KOK = os.path.dirname(os.path.abspath(__file__))
SONUC = f"{KOK}/reklam_sonuc.json"
GUNLUK_TL = 175   # sahibin 5 Aralık kararı: vergiler dahil toplam ~5.500 TL
GUN = 5
PLAN = ["s1-yikim", "s2-ucak", "s5-tunel", "s6-maden", "s3-mikser"]
ONEK = "Paydos | "


def _temiz(ad):
    v = os.environ.get(ad, "").strip().strip('"').strip("'")
    if v.upper().startswith(ad + "="):
        v = v[len(ad) + 1:].strip().strip('"').strip("'")
    return v


T = _temiz("META_ADS_TOKEN")
HESAP = re.sub(r"\D", "", _temiz("AD_ACCOUNT_ID"))
ACT = f"act_{HESAP}"
IG, PAGE = _temiz("IG_USER_ID"), _temiz("FB_PAGE_ID")
GIZLI = [x for x in (T, HESAP) if x]


def _sil(metin):
    for g in GIZLI:
        metin = metin.replace(g, "***")
    return re.sub(r"access_token=[A-Za-z0-9]+", "access_token=***", metin)


def istek(yol, veri=None, yontem=None):
    url = f"{API}/{yol}"
    if veri is None:
        url += ("&" if "?" in url else "?") + "access_token=" + T
        req = urllib.request.Request(url)
    else:
        govde = {k: (json.dumps(v) if isinstance(v, (dict, list)) else v) for k, v in veri.items()}
        govde["access_token"] = T
        req = urllib.request.Request(url, data=urllib.parse.urlencode(govde).encode(), method=yontem or "POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            v = json.loads(r.read().decode())
            if isinstance(v, dict):
                v.pop("paging", None)
            return {"ok": True, "veri": v}
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get("error", {})
            return {"ok": False, "hata": {k: err.get(k) for k in ("message", "type", "code", "error_subcode", "error_user_title", "error_user_msg")}}
        except Exception:
            return {"ok": False, "hata": f"HTTP {e.code}"}


def medya():
    k = json.load(open(f"{KOK}/kayit.json"))
    return {i: k.get(f"{i}:instagram", {}).get("sonuc", {}).get("id") for i in PLAN}


def tum_reeller():
    k = json.load(open(f"{KOK}/kayit.json"))
    t = json.load(open(f"{KOK}/takvim.json"))
    return {p["id"]: k.get(f'{p["id"]}:instagram', {}).get("sonuc", {}).get("id") for p in t
            if p.get("tur") == "reel" and k.get(f'{p["id"]}:instagram', {}).get("durum") == "yayinda"}


def izlenme(s):
    s["izlenme"] = {}
    for ad, mid in tum_reeller().items():
        if mid:
            r = istek(f"{mid}/insights?metric=views,reach,total_interactions")
            s["izlenme"][ad] = {x["name"]: x["values"][0]["value"] for x in r["veri"].get("data", [])} if r["ok"] else r


def sina(s):
    s["jeton_kimin"] = istek("me?fields=id,name")
    izin = istek("me/permissions")
    if izin["ok"]:
        s["izinler"] = sorted(p["permission"] for p in izin["veri"].get("data", []) if p.get("status") == "granted")
    else:
        s["izinler"] = izin
    h = istek(f"{ACT}?fields=name,account_status,currency,timezone_name,spend_cap,disable_reason")
    if h["ok"]:
        v = h["veri"]
        s["reklam_hesabi"] = {"ok": True, "ad": v.get("name"), "durum": v.get("account_status"),
                              "para_birimi": v.get("currency"), "saat_dilimi": v.get("timezone_name"),
                              "harcama_limiti_var": str(v.get("spend_cap", "0")) not in ("0", "", "None")}
    else:
        s["reklam_hesabi"] = h
    s["instagram"] = istek(f"{IG}?fields=username,followers_count,media_count")
    s["izlenme"] = {}
    for ad, mid in tum_reeller().items():
        if mid:
            r = istek(f"{mid}/insights?metric=views,reach,saved,shares,total_interactions")
            s["izlenme"][ad] = {x["name"]: x["values"][0]["value"] for x in r["veri"].get("data", [])} if r["ok"] else r


def mevcut():
    r = istek(f"{ACT}/campaigns?fields=id,name,status&limit=100")
    return {c["name"]: c for c in r["veri"].get("data", [])} if r["ok"] else {}


def taslak(s):
    var = mevcut()
    s["kurulanlar"] = {}
    for ad, mid in medya().items():
        adi = ONEK + ad
        k = {}
        sid = None
        if adi in var:                                  # yarım kalmış kurulum: eksik parçadan devam
            cid = var[adi]["id"]
            sets = istek(f"{cid}/adsets?fields=id").get("veri", {}).get("data", [])
            if sets:
                sid = sets[0]["id"]
                if istek(f"{sid}/ads?fields=id").get("veri", {}).get("data"):
                    s["kurulanlar"][ad] = {"zaten_var": cid, "durum": var[adi]["status"]}
                    continue
        else:
            c = istek(f"{ACT}/campaigns", {"name": adi, "objective": "OUTCOME_TRAFFIC", "status": "PAUSED",
                                            "special_ad_categories": [], "is_adset_budget_sharing_enabled": False})
            k["kampanya"] = c
            if not c["ok"]:
                s["kurulanlar"][ad] = k; continue
            cid = c["veri"]["id"]
        if not sid:
            st = istek(f"{ACT}/adsets", {
                "name": adi, "campaign_id": cid, "status": "PAUSED",
                "daily_budget": GUNLUK_TL * 100, "billing_event": "IMPRESSIONS",
                "optimization_goal": "VISIT_INSTAGRAM_PROFILE", "destination_type": "INSTAGRAM_PROFILE",
                "bid_strategy": "LOWEST_COST_WITHOUT_CAP",
                "targeting": {"geo_locations": {"countries": ["TR"]}, "age_min": 18,
                              "publisher_platforms": ["instagram"],
                              "targeting_automation": {"advantage_audience": 1}}})
            k["reklam_seti"] = st
            if not st["ok"]:
                s["kurulanlar"][ad] = k; continue
            sid = st["veri"]["id"]
        cr = istek(f"{ACT}/adcreatives", {"name": adi, "object_id": PAGE, "instagram_user_id": IG,
                                         "source_instagram_media_id": mid})
        k["gorsel"] = cr
        if not cr["ok"]:
            s["kurulanlar"][ad] = k; continue
        a = istek(f"{ACT}/ads", {"name": adi, "adset_id": sid, "status": "PAUSED",
                                 "creative": {"creative_id": cr["veri"]["id"]}})
        s["kurulanlar"][ad] = {"ok": a["ok"], "kampanya": cid, **({} if a["ok"] else {"hata": a})}


def durum_degistir(s, yeni):
    s["degisen"] = {}
    bitis = int((dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=GUN)).timestamp())
    for adi, c in mevcut().items():
        if not adi.startswith(ONEK):
            continue
        sets = istek(f"{c['id']}/adsets?fields=id")
        sonuc = []
        for st in (sets["veri"].get("data", []) if sets["ok"] else []):
            if yeni == "ACTIVE":
                sonuc.append(istek(st["id"], {"end_time": bitis, "daily_budget": GUNLUK_TL * 100}))
            for ad_ in istek(f"{st['id']}/ads?fields=id").get("veri", {}).get("data", []):
                sonuc.append(istek(ad_["id"], {"status": yeni}))
            sonuc.append(istek(st["id"], {"status": yeni}))
        sonuc.append(istek(c["id"], {"status": yeni}))
        s["degisen"][adi] = all(x["ok"] for x in sonuc) or [x for x in sonuc if not x["ok"]][:2]


def rapor(s):
    s["sonuclar"] = {}
    for adi, c in mevcut().items():
        if adi.startswith(ONEK):
            r = istek(f"{c['id']}/insights?fields=impressions,reach,clicks,actions&date_preset=maximum")
            s["sonuclar"][adi] = {"durum": c["status"], **(r["veri"].get("data", [{}]) or [{}])[0]} if r["ok"] else r


if __name__ == "__main__":
    islem = (open(f"{KOK}/reklam_iste.txt").read().split() or ["sina"])[0].strip().lower()
    s = {"zaman": dt.datetime.now(dt.timezone.utc).isoformat(), "islem": islem,
         "secretler": {"META_ADS_TOKEN": bool(T), "AD_ACCOUNT_ID": bool(HESAP), "IG_USER_ID": bool(IG), "FB_PAGE_ID": bool(PAGE)}}
    if T and HESAP:
        if islem == "sina":
            sina(s)
        elif islem == "taslak":
            taslak(s)
        elif islem == "ac":
            durum_degistir(s, "ACTIVE")
            izlenme(s)
        elif islem == "durdur":
            durum_degistir(s, "PAUSED")
        elif islem == "rapor":
            rapor(s)
    with open(SONUC, "w") as f:
        f.write(_sil(json.dumps(s, ensure_ascii=False, indent=1)))
    print("bitti:", islem)

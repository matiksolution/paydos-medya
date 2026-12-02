"""Paylaşım yapmadan bağlantı kontrolü. Jetonu asla yazdırmaz; sonucu yayin/kontrol_sonuc.json'a yazar."""
import json, os, datetime as dt, urllib.request, urllib.error

def _temiz(ad):
    """Secret'a yanlışlıkla 'AD=deger' yazılmışsa baştaki 'AD=' kısmını ve tırnak/boşlukları at."""
    v = os.environ.get(ad, "").strip().strip('"').strip("'")
    if v.upper().startswith(ad + "="):
        v = v[len(ad) + 1:].strip().strip('"').strip("'")
    return v


API = "https://graph.facebook.com/v25.0"


def _yaz(veri, dosya, **kw):
    """Kayda geçmeden önce jetonu (varsa) metinden siler."""
    metin = json.dumps(veri, **kw)
    if T:
        metin = metin.replace(T, "***")
    import re
    metin = re.sub(r"access_token=[A-Za-z0-9]+", "access_token=***", metin)
    dosya.write(metin)
    dosya.close()
T, IG, PAGE = (_temiz(k) for k in ("META_TOKEN", "IG_USER_ID", "FB_PAGE_ID"))


def get(path):
    sep = "&" if "?" in path else "?"
    try:
        with urllib.request.urlopen(f"{API}/{path}{sep}access_token={T}", timeout=60) as r:
            veri = json.loads(r.read().decode())
            if isinstance(veri, dict):
                veri.pop("paging", None)   # sayfalama bağlantıları jetonu içerir; asla kaydedilmez
            return {"ok": True, "veri": veri}
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get("error", {})
            return {"ok": False, "hata": {k: err.get(k) for k in ("message", "type", "code", "error_subcode")}}
        except Exception:
            return {"ok": False, "hata": f"HTTP {e.code}"}


sonuc = {"zaman": dt.datetime.now(dt.timezone.utc).isoformat(),
         "secretler": {"META_TOKEN": bool(T), "IG_USER_ID": bool(IG), "FB_PAGE_ID": bool(PAGE)},
         # jetonun kendisi yazılmaz, sadece biçimi
         "jeton_bicimi": {"uzunluk": len(T), "EAA_ile_basliyor": T.startswith("EAA"),
                          "tirnak_var": any(c in T for c in "\"'"), "bosluk_var": any(c.isspace() for c in T),
                          "iki_nokta_var": ":" in T, "virgul_var": "," in T,
                          "harf_rakam_disi": sorted({c for c in T if not c.isalnum()})[:5] and len({c for c in T if not c.isalnum()})},
         "jeton_ozel_karakterler": sorted({c for c in T if not c.isalnum()}),
         "id_ozel_karakterler": {"IG": sorted({c for c in IG if not c.isdigit()}), "PAGE": sorted({c for c in PAGE if not c.isdigit()})},
         "id_rakam_sayisi": {"IG": sum(c.isdigit() for c in IG), "PAGE": sum(c.isdigit() for c in PAGE)},
         "id_bicimi": {"IG_sadece_rakam": IG.isdigit(), "IG_uzunluk": len(IG),
                       "PAGE_sadece_rakam": PAGE.isdigit(), "PAGE_uzunluk": len(PAGE)}}
if T:
    sonuc["jeton_kimin"] = get("me?fields=id,name")
    if PAGE:
        sonuc["sayfa"] = get(f"{PAGE}?fields=id,name,instagram_business_account")
    if IG:
        sonuc["instagram"] = get(f"{IG}?fields=id,username,followers_count,media_count")
        sonuc["ig_kota"] = get(f"{IG}/content_publishing_limit?fields=quota_usage,config")
    s = sonuc
    me = s["jeton_kimin"].get("veri", {}).get("id")
    bagli = s.get("sayfa", {}).get("veri", {}).get("instagram_business_account", {}).get("id")
    s["ozet"] = {
        "jeton_sayfa_jetonu_mu": me == PAGE,
        "sayfa_okundu": s.get("sayfa", {}).get("ok", False),
        "instagram_okundu": s.get("instagram", {}).get("ok", False),
        "ig_id_sayfaya_bagli_olanla_ayni": bagli == IG if bagli else None,
        "paylasim_kotasi_okundu": s.get("ig_kota", {}).get("ok", False),
    }
_yaz(sonuc, open(os.path.join(os.path.dirname(__file__), "kontrol_sonuc.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(json.dumps(sonuc.get("ozet", sonuc["secretler"]), ensure_ascii=False))

# Son paylaşımların durumu (kayit.json'dan)
try:
    k = json.load(open(os.path.join(os.path.dirname(__file__), "kayit.json"), encoding="utf-8"))
    son = {}
    for ad, v in k.items():
        r = v.get("sonuc") or {}
        if ad.endswith(":instagram") and r.get("id"):
            son[ad] = get(f'{r["id"]}?fields=permalink,media_product_type,is_ai_generated,timestamp,like_count,comments_count')
            # reel izlenmeleri (story verisi 24 saatte silindiği için yalnızca reel; her reel için tek istek)
            if son[ad].get("veri", {}).get("media_product_type") == "REELS":
                son[ad]["izlenme"] = get(f'{r["id"]}/insights?metric=views,reach,saved,shares,total_interactions,ig_reels_avg_watch_time')
    son["facebook_reels"] = get(f"{PAGE}/video_reels?fields=id,status,permalink_url,created_time,views&limit=10")
    sonuc["son_paylasimlar"] = son
    _yaz(sonuc, open(os.path.join(os.path.dirname(__file__), "kontrol_sonuc.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
except FileNotFoundError:
    pass

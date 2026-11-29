"""Paydos yayın robotu: yayin/takvim.json'daki zamanı gelmiş paylaşımları
Meta'nın resmi API'si ile Instagram ve Facebook'a gönderir. Medya dosyaları Meta'ya doğrudan yüklenir; depo gizli olabilir.

Gerekli GitHub Secrets (Ayarlar > Secrets and variables > Actions):
  META_TOKEN   : Facebook sayfasının uzun ömürlü erişim anahtarı (asla sohbete yapıştırma)
  IG_USER_ID   : Instagram profesyonel hesap kimliği
  FB_PAGE_ID   : Facebook sayfa kimliği
"""
import json, os, sys, time, datetime as dt, urllib.request, urllib.parse

def _temiz(ad):
    """Secret'a yanlışlıkla 'AD=deger' yazılmışsa baştaki 'AD=' kısmını ve tırnak/boşlukları at."""
    v = os.environ.get(ad, "").strip().strip('"').strip("'")
    if v.upper().startswith(ad + "="):
        v = v[len(ad) + 1:].strip().strip('"').strip("'")
    return v


API = "https://graph.facebook.com/v25.0"
TOKEN = _temiz("META_TOKEN")
IG = _temiz("IG_USER_ID")
PAGE = _temiz("FB_PAGE_ID")
HERE = os.path.dirname(os.path.abspath(__file__))
KOK_DEPO_ = os.path.dirname(HERE)
# Depo herkese açıkken Meta dosyayı bu adresten çeker (kanıtlanmış yol). Gizli depoya geçişte boşaltılır ve
# doğrudan yüklemeye geçilir; Instagram'ın doğrudan yüklemesi büyük videolarda henüz güvenilir değil (test: 29.11).
RAW = "https://raw.githubusercontent.com/matiksolution/paydos-medya/main/"
TAKVIM = os.path.join(HERE, "takvim.json")
KAYIT = os.path.join(HERE, "kayit.json")
GEC_KALMA_SINIRI = dt.timedelta(hours=6)  # 6 saatten eski kaçmış paylaşımı atla, kendiliğinden geç gönderme


def req(method, url, data=None, headers=None):
    body = urllib.parse.urlencode(data).encode() if data and not isinstance(data, bytes) else data
    r = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            return json.loads(resp.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code}: {e.read().decode()[:500]}")


def ig_bekle(cid):
    for _ in range(60):
        s = req("GET", f"{API}/{cid}?fields=status_code,status&access_token={TOKEN}")
        if s.get("status_code") == "FINISHED":
            return
        if s.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram işleyemedi: {s}")
        time.sleep(10)
    raise RuntimeError("Instagram video işleme zaman aşımı")


def _yol(m):
    return os.path.join(KOK_DEPO_, m)


def _yukle(url, m, auth):
    """Dosyayı Meta sunucusuna doğrudan gönderir; herkese açık bağlantı gerekmez (depo gizli kalabilir)."""
    veri = open(_yol(m), "rb").read()
    return req("POST", url, veri, {"Authorization": f"OAuth {TOKEN}", "offset": "0",
                                   "file_size": str(len(veri)), "Content-Type": "application/octet-stream"})


def _video_mu(m):
    if not m.lower().endswith(".mp4"):
        raise RuntimeError(f"Gizli depoda yalnızca video (mp4) gönderilebilir: {m}")


def ig_video(p, tip, ekstra=None):
    m = _liste(p)[0]
    _video_mu(m)
    if RAW:
        alan = {"media_type": tip, "video_url": RAW + m, "access_token": TOKEN}
        alan.update(ekstra or {})
        c = req("POST", f"{API}/{IG}/media", alan)
        ig_bekle(c["id"])
        return c["id"]
    alan = {"media_type": tip, "upload_type": "resumable", "access_token": TOKEN}
    alan.update(ekstra or {})
    c = req("POST", f"{API}/{IG}/media", alan)
    _yukle(c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{API.rsplit('/',1)[1]}/{c['id']}", m, True)
    ig_bekle(c["id"])
    return c["id"]


def ig_reel(p):
    cid = ig_video(p, "REELS", {"caption": p.get("metin", ""), "share_to_feed": "true",
                                "thumb_offset": str(p.get("kapak_ms", 0)),
                                "is_ai_generated": "true" if p.get("ai_etiketi", True) else "false"})
    return req("POST", f"{API}/{IG}/media_publish", {"creation_id": cid, "access_token": TOKEN})


def ig_story(p):
    cid = ig_video(p, "STORIES", {"is_ai_generated": "true" if p.get("ai_etiketi", False) else "false"})
    return req("POST", f"{API}/{IG}/media_publish", {"creation_id": cid, "access_token": TOKEN})


def fb_video(kenar, m):
    _video_mu(m)
    s = req("POST", f"{API}/{PAGE}/{kenar}", {"upload_phase": "start", "access_token": TOKEN})
    if RAW:
        req("POST", s["upload_url"], b"", {"Authorization": f"OAuth {TOKEN}", "file_url": RAW + m})
    else:
        _yukle(s["upload_url"], m, True)
    return s["video_id"]


def fb_reel(p):
    vid = fb_video("video_reels", _liste(p)[0])
    return req("POST", f"{API}/{PAGE}/video_reels", {
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": p.get("metin", ""), "access_token": TOKEN})


def _liste(p):
    m = p["medya"]
    return m if isinstance(m, list) else [m]


def fb_story(p):
    vid = fb_video("video_stories", _liste(p)[0])
    return req("POST", f"{API}/{PAGE}/video_stories", {"upload_phase": "finish", "video_id": vid, "access_token": TOKEN})


def _desteklenmiyor(p):
    raise RuntimeError("Kaydırmalı/görsel gönderi kullanılmıyor (yalnızca reel ve story).")


ISLEM = {("instagram", "reel"): ig_reel, ("instagram", "story"): ig_story, ("facebook", "reel"): fb_reel,
         ("instagram", "post"): _desteklenmiyor, ("facebook", "post"): _desteklenmiyor, ("facebook", "story"): fb_story}
ERKEN = dt.timedelta(minutes=0)   # saatinde paylaşımı bekçi yapar; zamanlayıcı yalnızca yedek
EN_FAZLA_DENEME = 1   # hata olursa tekrar denemez: mükerrer riskine karşı; uyarı açılır, elle bakılır


import subprocess
KOK_DEPO = os.path.dirname(HERE)


def _git(*a):
    return subprocess.run(["git", *a], cwd=KOK_DEPO, capture_output=True, text=True)


def _tazele():
    """Depodaki en güncel kaydı çek (başka bir robotun yaptıklarını görmek için)."""
    _git("fetch", "-q", "origin", "main")
    _git("reset", "-q", "--hard", "origin/main")
    return json.load(open(KAYIT, encoding="utf-8")) if os.path.exists(KAYIT) else {}


def _gonder(kayit, mesaj):
    json.dump(kayit, open(KAYIT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    _git("add", "yayin/kayit.json")
    _git("commit", "-q", "-m", mesaj)
    return _git("push", "-q", "origin", "HEAD:main").returncode == 0


def _sahiplen(k):
    """KİLİT: paylaşmadan önce kaydı 'isleniyor' yapıp depoya iter. İtme başarısızsa başka bir robot
    aynı anda çalışıyor demektir; en güncel kayda bakıp tekrar dener. Böylece aynı paylaşım iki kez çıkmaz."""
    for _ in range(6):
        kayit = _tazele()
        onceki = kayit.get(k, {})
        if onceki.get("durum") in ("yayinda", "isleniyor") or onceki.get("deneme", 0) >= EN_FAZLA_DENEME:
            return None
        kayit[k] = {"durum": "isleniyor", "zaman": dt.datetime.now(dt.timezone.utc).isoformat(),
                    "deneme": onceki.get("deneme", 0)}
        if _gonder(kayit, f"isleniyor: {k}"):
            return onceki
        time.sleep(3)
    return None


def _sonucla(k, deger):
    for _ in range(6):
        kayit = _tazele()
        kayit[k] = deger
        if _gonder(kayit, f"yayin kaydi: {k}"):
            return
        time.sleep(3)


def main():
    if not (TOKEN and IG and PAGE):
        print("META_TOKEN / IG_USER_ID / FB_PAGE_ID tanımlı değil; çıkıyorum."); return 0
    kayit = _tazele()
    takvim = json.load(open(TAKVIM, encoding="utf-8"))
    simdi = dt.datetime.now(dt.timezone.utc)
    for p in takvim:
        zaman = dt.datetime.fromisoformat(p["zaman"])
        if zaman > simdi + ERKEN or p.get("durum") == "taslak":
            continue
        for ag in p["aglar"]:
            k = f'{p["id"]}:{ag}'
            if simdi - zaman > GEC_KALMA_SINIRI:
                if k not in kayit:
                    _sonucla(k, {"durum": "atlandi", "neden": "zamanı 6 saatten fazla geçmişti"})
                continue
            onceki = _sahiplen(k)
            if onceki is None:
                continue
            try:
                sonuc = ISLEM[(ag, p["tur"])](p)
                _sonucla(k, {"durum": "yayinda", "sonuc": sonuc, "zaman": dt.datetime.now(dt.timezone.utc).isoformat()})
                print("YAYINDA", k, sonuc)
            except Exception as e:  # noqa
                _sonucla(k, {"durum": "hata", "hata": str(e)[:500], "zaman": dt.datetime.now(dt.timezone.utc).isoformat(),
                             "deneme": onceki.get("deneme", 0) + 1})
                print("HATA", k, e)
    return 0


if __name__ == "__main__":
    sys.exit(main())

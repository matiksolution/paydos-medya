"""Paylaşım YAPMADAN doğrudan yükleme testi: dosyayı Meta'ya gönderir, işlenmesini bekler, yayınlamaz.
Instagram kapsayıcıları yayınlanmazsa 24 saatte kendiliğinden silinir; Facebook videosu 'finish' çağrılmadığı için taslakta kalır.
Sonuç yayin/yukleme_testi_sonuc.json'a jetonsuz yazılır."""
import json, os, re, sys, time, datetime as dt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import yayinla as Y

sonuc = {"zaman": dt.datetime.now(dt.timezone.utc).isoformat()}


def dene(ad, f):
    try:
        sonuc[ad] = {"ok": True, "veri": f()}
    except Exception as e:  # noqa
        sonuc[ad] = {"ok": False, "hata": str(e)[:400]}


story = "videos/story_haklarin1_sabah.mp4"
reel = "videos/paydos_haklarin1_ucret_v1.mp4"


def ig(tip, m, ekstra):
    cid = Y.ig_video({"medya": m}, tip, ekstra)
    return Y.req("GET", f"{Y.API}/{cid}?fields=status_code&access_token={Y.TOKEN}")


def fb(kenar, m):
    vid = Y.fb_video(kenar, m)
    time.sleep(20)
    return Y.req("GET", f"{Y.API}/{vid}?fields=status&access_token={Y.TOKEN}").get("status")


def adimli(tip, m, ekstra):
    alan = {"media_type": tip, "upload_type": "resumable", "access_token": Y.TOKEN}
    alan.update(ekstra)
    try:
        c = Y.req("POST", f"{Y.API}/{Y.IG}/media", alan)
    except Exception as e:  # noqa
        return {"adim": "kapsayici", "hata": str(e)[:300]}
    try:
        u = Y._yukle(c["uri"], m, True)
    except Exception as e:  # noqa
        return {"adim": "yukleme", "uri_var": bool(c.get("uri")), "hata": str(e)[:300]}
    try:
        Y.ig_bekle(c["id"])
    except Exception as e:  # noqa
        return {"adim": "isleme", "yukleme_cevap": u, "hata": str(e)[:300]}
    return {"adim": "bitti", "yukleme_cevap": u}


dene("reel_kucuk_sade", lambda: adimli("REELS", story, {}))
dene("reel_buyuk_sade", lambda: adimli("REELS", reel, {}))
dene("reel_buyuk_tam", lambda: adimli("REELS", reel, {"caption": "test", "share_to_feed": "true",
                                                      "thumb_offset": "21300", "is_ai_generated": "true"}))

metin = json.dumps(sonuc, ensure_ascii=False, indent=1)
if Y.TOKEN:
    metin = metin.replace(Y.TOKEN, "***")
metin = re.sub(r"access_token=[A-Za-z0-9]+", "access_token=***", metin)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "yukleme_testi_sonuc.json"), "w", encoding="utf-8").write(metin)
print(json.dumps({k: v.get("ok") for k, v in sonuc.items() if isinstance(v, dict)}))

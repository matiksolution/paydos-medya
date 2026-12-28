# Yayın robotu: öğrenilenler

1. **26 Kasım, mükerrer story ve reel.** Meta engeli kalkınca kaydı elle sıfırlayıp yeniden paylaştırdım. Aynı anda arka planda çalışan bekçi de sıfırlanan kaydı gördü ve aynı paylaşımı ikinci kez yaptı.
   - Düzeltme: Her paylaşımdan önce kayıt "isleniyor" diye depoya kilitleniyor (git push). Kilidi alamayan robot paylaşmıyor. İki robot aynı anda çalışsa da aynı paylaşım bir kez çıkar.
   - Hata olursa otomatik tekrar deneme yok (EN_FAZLA_DENEME = 1). Bunun yerine GitHub'da uyarı açılıyor.
   - Kural: Kayıt elle sıfırlanmaz. Yeniden paylaşım gerekiyorsa takvime yeni kimlikli bir satır eklenir.
2. **26 Kasım, 10:30 story kaçtı.** GitHub zamanlayıcısı saatlerce çalışmadı. Düzeltme: kendini yeniden başlatan bekçi.
3. **26 Kasım, 18:00 kaçtı.** Meta API erişimini engelledi. Düzeltme: paylaşım hatasında GitHub konusu açılıyor, sahibine bildirim gidiyor.
4. **Her paylaşımdan sonra** son paylaşımlar listelenip mükerrer olup olmadığına bakılır (temizlik.py).

## İzlenme dersleri (29 Kasım 2026)
Rakamlar: 32 milyon (rail, açık) 19K · Yıkım (Sahada) 9,1K · Uçak (Sahada) birkaç saatte 2,1K · Robot (Teknoloji) 524 · İşgücü (rail, koyu) 187.
- Kapak karesi boş kutu ya da koyu zemin olmasın. İşgücü kapağı boş bir çerçeveydi, en az izlenen o oldu. Kapakta büyük bir rakam ya da merak sorusu ve somut bir nesne olmalı (NASIL İNECEK, FRENE BASMAZ, 32 MİLYON).
- Somut "nasıl çalışır" anlatımı (makine, araç, şantiye) tutuyor. Kartlarla anlatım slayt gibi kalıyor.
- Tartışma sorusu ("yerini alacak mı?") ve soyut konu, somut bir sahneyle açılmazsa zayıf kalıyor.
- Büyük, herkesi ilgilendiren bir rakam (32 milyon) kartlı videoyu bile taşıyabiliyor.
- Bundan sonra: her videoda ilk saniyede somut sahne + soru, kapakta büyük yazı; kart videolar sahne ve yakın çekim düzenine çevrilecek.

## Beğeni dersleri (2 Aralık 2026)
Takipçi 448 (29 Kasım: 441). Reel beğenileri: Yıkım 68 · Uçak 35 · Robot 7 · Mikser 7 (1 günlük) · Büyük resim 5 · Ücret 3.
- Meta jetonunda izlenme izni yok (instagram_manage_insights); izlenme, erişim ve izleme süresi okunamıyor. İzin eklenince kontrol bunları da yazar.
- Tutan tek biçim hala Sahada "nasıl çalışır": somut makine ya da olay. Bilgi/hak videoları (ücret, büyük resim) en alttaydı.
- Videolar 55-60 sn; izleme süresi okunamadığı için kısaltmanın etkisi henüz ölçülemedi.

## Beğeni dersleri (5 Aralık 2026)
Takipçi 447. Reel beğenileri: Yıkım 69 · Uçak 36 · Tünel 18 (1,5 gün) · Maden 17 (1 gün) · Robot 7 · Mikser 7 · Büyük resim 5 · Ücret 3 · İş kazası 2.
- Sahada "nasıl çalışır" yine önde; yeni kısa düzendeki tünel ve maden ilk günlerinde eski mikserin iki katından fazla beğeni aldı.
- İş kazası (rakam/istatistik) en altta: istatistik ağırlıklı içerik tutmuyor.
- Reklam başlıyor: 5 video x 250 TL/gün x 5 gün.

## İzlenme dersleri (5 Aralık 2026, izlenme izni açıldı)
İzlenme: Yıkım 8.129 · Uçak 2.928 · Mikser 1.709 · Tünel 1.405 · Maden 1.387 · Robot 555 · Büyük resim 202 · İş kazası 172 · Ücret 46.
- 250 altında kalan üçü de rakam/hak/istatistik videosu. Bu biçim bırakıldı.
- Sahada videoları da her yenisinde düşüyor (8,1K → 2,9K → 1,7K → 1,4K). Konu tek başına yetmiyor; ilk saniye ve kapak her videoda yeniden sınanacak.
- Reklam 5 Aralık'ta açıldı: 5 reel x 175 TL/gün x 5 gün, hedef profil ziyareti.

## Haftalık analiz (7 Aralık 2026)
Takipçi 578 (5 Aralık: 447, +131; reklam günleri). İzlenme: Yıkım 8.629 · Uçak 3.431 · Tuz 2.417 (2 gün) · Mikser 2.324 · Maden 2.258 · Tünel 2.160 · Robot 974 · İş kazası 848 · Ücret 612 · Köprü 548 (12 saat). Beğeni: Yıkım 74 · Uçak 38 · Maden 25 · Tünel 23 · Tuz 18 · Mikser 8.
- Tuz reklamsız 2 günde 2,4 bin izlenmeyle haftanın en iyi yeni reel'i; 100 izlenmede 1,3 etkileşim. Gece işi + herkesin gördüğü somut şey tutuyor.
- Reklamda (48 saat) en ucuz tıklama Yıkım ve Tünel; Uçak ve Mikser ortalamanın %10 üstünde. Mikser durduruldu, yerine Tuz açıldı.
- Maden reklamı 48 saatte hiç gösterim almadı; reklam açılınca ilk gün gösterim kontrol edilecek.
- Reklam raporu profil ziyaretini 0 okuyor; maliyet şimdilik tıklamaya göre. Takipçi artışı ayrıca izlenecek.


## Elektrik / canlı bakım: en başarılı iş (9 Aralık 2026)
Elektrik: ilk 3,5 saatte reklamsız 6.874 izlenme; 13 saatte 24.645 izlenme · 763 etkileşim · 173 kaydetme · 73 paylaşım (reklam 8 Aralık 21:36'da açıldı). İkinci sıradaki Yıkım 9.028 izlenme, 15 kaydetme, 11 paylaşım. Takipçi 773 (7 Aralık: 578).
- Tutan şey: herkesin her gün gördüğü bir şeyin arkasındaki tehlikeli usta işi + imkansız gibi duran evet/hayır sorusu + "üç yol" diye sayarak ilerleme + en şaşırtıcısı sonda.
- Kaydetme ve paylaşmayı izleyicinin kendi hayatına dönen güvenlik cümlesi getirdi ("Evde bile sigortayı kapatmadan elektriğe dokunma").
- 73 sn uzunluk izlenmeyi düşürmedi; kısa videolar (25-35 sn) henüz bu seviyeye çıkmadı. Uzunluk kuralı sahibe soruldu.

## Haftalık analiz (14 Aralık 2026)
Takipçi 961 (7 Aralık: 578, +383; ara hedef 31 Ocak 10 bin). Beğeni: Elektrik 1.063 · Yıkım 76 · Maden 45 · Uçak 42 · Tuz 40 · Takograf 34 · Tünel 31 · Köprü 25 · Çay 20 · Asansör 16 · Doğal gaz 11 · Merdiven 7 (2 gün) · Bulaşık 7 (1 gün).
- Elektrik'ten sonra hiçbir reel 50 beğeniyi geçmedi. Makine anlatan "nasıl çalışır" (merdiven, bulaşık, doğal gaz) en altta; tehlikeli usta işi + kişisel güvenlik cümlesi (Elektrik, Takograf) üstte. Yeni konular bu çizgide seçiliyor (itfaiye, su altı kaynakçısı).
- Meta izlenme izni yine kapandı: 14 Aralık'ta reel izlenmesi "(#10) uygulamanın izni yok" hatası verdi; yalnızca beğeni ve takipçi okunabiliyor. İzin düzelene kadar karşılaştırma beğeniye göre.

## Haftalık analiz (21 Aralık 2026)
Takipçi 971 (14 Aralık: 961, +10; reklamsız hafta, ara hedef 31 Ocak 10 bin). Haftanın yeni reel'leri, beğeni: Makinist 15 (1 gün) · Vinç 11 · Pompa 11 · Cam 11 · Rüzgar 8 · Ekmek 4 · Depo 0. Elektrik 1.141 (+78, hala beğeni alıyor).
- Reklamsız haftada büyüme durdu: 7 yeni reel toplam 60 beğeni, haftada 10 takipçi. 10 bine yetişmek için haftada ~1.500 takipçi gerekiyor.
- Elektrik çizgisi (tehlikeli usta işi) tek başına yetmedi: Cam ve Rüzgar 8-11'de kaldı. En iyisi Makinist; izleyicinin kendine sorduğu korku sorusu ("uyuyakalırsa?").
- Üretim/makine anlatan (Ekmek, Depo, Pompa, Vinç) yine en altta. Konu "bu benim hayatımda ne değiştirir" sorusuna cevap vermeli.
- Sahibin isteğiyle yeni yön sınanıyor: herkesin elindeki şeyin sırrı (sahte para, 28 Aralık) ve polis çevirmesi (30 Aralık).
- İzlenme izni hala kapalı (#10); karşılaştırma beğeniye göre.

## Haftalık analiz (28 Aralık 2026)
Takipçi 973 (21 Aralık: 971, +2; reklamsız ikinci hafta, ara hedef 31 Ocak 10 bin). Haftanın yeni reel'leri, beğeni: Haritacı 46 · Palamut 18 (2 gün) · Su altı 17 · İtfaiye 11 · Buz çözme 9 (1 gün) · Kanal 7. Elektrik 1.164 (+23).
- Haftanın en iyisi Haritacı: takipçi sorusuyla açıldı ("bunu bir takipçimiz sordu"); Elektrik dışında son üç haftanın en yüksek beğenisi. Takipçi sorusu biçimi yeniden sınanacak.
- Tehlikeli usta işi (İtfaiye, Su altı, Kanal) bu hafta da 20 beğeninin altında; tek başına yetmiyor. Sahibin yönü (herkesin elindeki şeyin sırrı: para, yumurta kodu) 28 Aralık'tan itibaren ölçülecek.
- Reklamsız iki haftada toplam +12 takipçi. 10 bin hedefi reklamsız tutmuyor.
- İzlenme izni hala kapalı (#10); karşılaştırma beğeniye göre.


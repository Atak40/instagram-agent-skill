# 30 Saniyede Psikoloji — Kurulum Rehberi

Kanal adı önerisi: **Inner Echo** (YouTube `@innerecho30`, Instagram `@innerecho.tr`)

## Hazır olanlar (`videolar/` klasörü, 7 gün)
Her videoda:
- `senaryo.md` → İngilizce seslendirme + her sahnenin görsel komutu + saniyesi
- `altyazi/` → 6 dil `.srt` (EN, TR, ES, PT, DE, FR)
- `youtube.txt` / `instagram.txt` → başlık, açıklama, hashtag, yayın tarihi
- `kapak_youtube.png` (EN) / `kapak_instagram.png` (TR)

## Ücretsiz araçlar (hepsi bu kadar)
| İş | Araç | Link |
|---|---|---|
| Görsel + hareket | **Meta AI** (görsel üret → "Animate") | meta.ai |
| Yedek görsel | Bing Image Creator | bing.com/create |
| Ses (EN) + montaj + altyazı | **CapCut** (masaüstü, ücretsiz) | capcut.com |
| Paylaşım planlama | YouTube Studio + Meta Business Suite | studio.youtube.com, business.facebook.com |

## Bir video nasıl yapılır (~15 dk)
1. `senaryo.md`'deki 6 🎨 komutunu Meta AI'a tek tek yapıştır, dikey (9:16) seç, indir.
2. CapCut → Yeni proje 9:16 → 6 görseli sırayla koy, her biri **4.5 sn** (son görsel 5.5 sn).
3. Hareket yoksa her görsele "Zoom in" animasyonu ver.
4. Metin → 🎙️ satırı yaz → **Text to speech** → İngilizce erkek/kadın ses (hep aynısı). Her sesi kendi saniyesine (0 / 4.5 / 9 / 13.5 / 18 / 22.5) koy.
5. Arka plana CapCut "Audio" → hüzünlü piyano müziği, ses %15.
6. **YouTube çıktısı:** altyazısız dışa aktar (1080p).
7. **Instagram çıktısı:** Captions → **Import** → `altyazi/tr.srt` → dışa aktar.

## YouTube'a bağlama
1. YouTube Studio → Yükle → videoyu seç.
2. Başlık/açıklama: `youtube.txt`'den kopyala. Küçük resim: `kapak_youtube.png` *(Shorts'ta küçük resim mobilde videodan seçilir; masaüstünde yükleme açıksa yükle)*.
3. **Altyazılar** → Dil ekle → her dil için "Dosya yükle → Zamanlamalı" → ilgili `.srt`. 6 kez.
4. Görünürlük → **Planla** → tarih, **21:00**.

## Instagram'a bağlama
1. Instagram'ı **Profesyonel hesap** yap (Ayarlar → Hesap türü).
2. business.facebook.com → Instagram'ı bağla.
3. Planlayıcı → Reel oluştur → TR altyazılı videoyu yükle → `instagram.txt`'yi yapıştır.
4. Kapak: "Kapak düzenle" → `kapak_instagram.png` yükle.
5. **Planla** → tarih, **21:00**.

> İpucu: Pazar günü 7 videoyu birden yap, ikisinde de bir hafta önceden planla. Her gün 21:00'de kendiliğinden çıkar.

## Yeni haftalar
Claude'a "8-14. günü yaz" de. Yeni videolar `videos.py`'ye eklenir, `python3 build.py` her şeyi üretir.
Kapağa kendi görselini koymak için: videonun klasörüne `bg.png` (1. sahne görseli) koy, `build.py`'yi tekrar çalıştır.

# 30 Saniyede Psikoloji — Kurulum Rehberi

Kanal adı önerisi: **Inner Echo** (YouTube `@innerecho30`, Instagram `@innerecho.tr`)

## Hazır olanlar (`videolar/` klasörü, 7 gün)
Her videoda:
- `senaryo.md` → İngilizce seslendirme + her sahnenin görsel komutu + saniyesi
- `altyazi/` → 6 dil `.srt` (EN, TR, ES, PT, DE, FR)
- `youtube.txt` / `instagram.txt` → başlık, açıklama, hashtag, yayın tarihi
- `kapak_youtube.png` (EN) / `kapak_instagram.png` (TR)

## Videolar hazır
Her klasörde `youtube.mp4` (temiz) ve `instagram.mp4` (Türkçe altyazılı) var. 28 sn, 1080x1920, İngilizce ses + müzik.
Yeniden üretmek için: `python3 render.py` (ücretsiz Piper sesi: en_US-ryan-high). Ardından `python3 build.py` kapakları yeniler.

## YouTube'a bağlama
1. YouTube Studio → Yükle → videoyu seç.
2. `youtube.mp4`'ü yükle. Başlık/açıklama: `youtube.txt`'den kopyala. Küçük resim: `kapak_youtube.png` *(Shorts'ta küçük resim mobilde videodan seçilir; masaüstünde yükleme açıksa yükle)*.
3. **Altyazılar** → Dil ekle → her dil için "Dosya yükle → Zamanlamalı" → ilgili `.srt`. 6 kez.
4. Görünürlük → **Planla** → tarih, **21:00**.

## Instagram'a bağlama
1. Instagram'ı **Profesyonel hesap** yap (Ayarlar → Hesap türü).
2. business.facebook.com → Instagram'ı bağla.
3. Planlayıcı → Reel oluştur → `instagram.mp4`'ü yükle → `instagram.txt`'yi yapıştır.
4. Kapak: "Kapak düzenle" → `kapak_instagram.png` yükle.
5. **Planla** → tarih, **21:00**.

> Haftada bir, 7 videoyu birden yükle, ikisinde de bir hafta önceden planla. Her gün 21:00'de kendiliğinden çıkar.

## Yeni haftalar
Claude'a "8-14. günü yaz" de. Yeni videolar `videos.py`'ye eklenir, `python3 build.py` her şeyi üretir.
Kapağa kendi görselini koymak için: videonun klasörüne `bg.png` (1. sahne görseli) koy, `build.py`'yi tekrar çalıştır.

## Tam otomatik paylaşım? (önerilmez)
- YouTube API: Google'ın onaylamadığı uygulamaların yüklediği videolar **gizli** kalır. Studio'da planlamak daha iyi.
- Instagram API: Meta geliştirici uygulaması + Facebook sayfası + token gerekir. Business Suite planlayıcısı ücretsiz ve aynı işi yapar.

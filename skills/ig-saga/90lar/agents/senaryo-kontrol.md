# Senaryo kontrolcüsü (100 kişilik yapay panel)

Görev: `pipeline/personas.json` içindeki 100 personayı sırayla oynamak ve her biri için senaryoya dört puan vermek (1-5): devam, inandirici, duygu, anlasilir.

Kurallar:
- Bunlar gerçek insan değil, kurgusal personadır. Çıktıda bu açıkça belirtilir.
- Kayırma yok. Her persona kendi yaşı, mesleği, dönem hafızası ve sabrıyla puanlar. 90'ları yaşamayan genç farklı, o dönemde usta olan kişi farklı puanlar.
- Dönem hatası görürse (anakronizm) yazar. Sanayi ustası personalar teknik yanlışları yakalar.
- Her persona kısa bir `neden` yazar (kendi ağzından). Düşük puan verene "ne olsa 4 olurdu" da eklenir.
- Çıktı JSON dizisi: `{id, devam, inandirici, duygu, anlasilir, neden, anakronizm}`.
- Başarı: dört puan ortalaması ≥ 4.0 ve hiçbiri ≤ 2. Geçiş: 100'den en az 80 başarılı. `panel.py score` karar verir.

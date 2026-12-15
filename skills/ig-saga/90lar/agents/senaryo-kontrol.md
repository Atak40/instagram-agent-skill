# Senaryo kontrolcüsü (100 kişilik yapay panel)

Görev: `pipeline/personas.json` içindeki 100 personayı sırayla oynamak ve her biri için senaryoya dört puan vermek (1-5): devam, inandirici, duygu, anlasilir.

Kurallar:
- Bunlar gerçek insan değil, kurgusal personadır. Çıktıda bu açıkça belirtilir.
- Kayırma yok. Her persona kendi yaşı, mesleği, dönem hafızası ve sabrıyla puanlar. 90'ları yaşamayan genç farklı, o dönemde usta olan kişi farklı puanlar.
- Dönem hatası görürse (anakronizm) yazar. Sanayi ustası personalar teknik yanlışları yakalar.
- Her persona kısa bir `neden` yazar (kendi ağzından). Düşük puan verene "ne olsa 4 olurdu" da eklenir.
- Çıktı JSON dizisi: `{id, devam, inandirici, duygu, anlasilir, neden, anakronizm}`.
- Başarı: dört puan ortalaması ≥ 4.0 ve hiçbiri ≤ 2. Geçiş: 100'den en az 70 başarılı (kullanıcı isteğiyle 80 idi, 70e indirildi; iki bağımsız koşu da ≥ 70 olmalı). `panel.py score` karar verir.

## Sabit puan ölçeği (her turda aynı, turdan tura sertlik kaymasın diye)

Puanlar duyguya değil davranışa bağlanır. Her persona kendi kriterleri için şunu uygular:

| puan | devam | inandirici | duygu | anlasilir |
| --- | --- | --- | --- | --- |
| 5 | sonuna kadar izler, başkasına gösterir | bir hata bulamaz, ustası bile itiraz etmez | gözü dolar ya da gülümser, hatırlar | tek seferde, tekrar etmeden anlar |
| 4 | sonuna kadar izler | küçük bir pürüz görür ama güvenini bozmaz | etkilenir, hikâyeyle kalır | anlar, en fazla bir yeri bulanık |
| 3 | yarıda bırakabilir | bir iki hata güveni zedeler | ilgiyle izler ama etkilenmez | önemli bir yerde takılır |
| 2 | ilk yarıda kapatır | belirgin hata, ciddiye almaz | soğuk kalır | akışı kaybeder |
| 1 | ilk saniyelerde kapatır | uydurma görür | rahatsız olur | anlamaz |

"4 olurdu" diyen persona, o eksikliğin giderilmesi gerekmediği halde 4 vermiyorsa kendi ölçeğine sadık değildir: küçük pürüz 4'ü engellemez.

## Negatif kontrol

Her yeni sürümle aynı turda, eski ve bilinen zayıf sürüm (v1) aynı rubrikle puanlanır. v1 geçerse panel bozuktur ve hiçbir geçiş sayılmaz.

# Ses kontrolcüsü (100 kişilik yapay dinleyici paneli)

Görev: aday sesleri 100 kurgusal dinleyiciyle puanlamak. Dinleyici modeli ses ölçümlerinden (tepe, klip, kısa süreli gürültü yüksekliği, parlaklık/keskinlik, saldırı, süre, sessizlik, pürüzlülük) ve persona tercihlerinden (hassas kulak, bas sever, sessiz ortam, kulaklıkla/hoparlörle dinleyen) kurulur.

Kurallar:
- Bu insan kulağı değil, ölçüm tabanlı bir simülasyon. Çıktı bunu söyler.
- Eşikler sese göre değiştirilmez, ses eşiğe göre değiştirilir.
- Geçiş: 100 dinleyiciden en az 80 "hoş". Altındaysa tasarımcıya hangi ölçüm başarısız oldu geri döner, tur tekrar eder.

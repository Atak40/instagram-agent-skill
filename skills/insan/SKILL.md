---
name: insan
description: >-
  Yapay zekâ gibi değil, insan gibi yaz. Wikipedia editörlerinin "Signs of AI
  writing" listesindeki kalıplardan (uzun tire, "derinlemesine bakalım",
  "zengin bir doku", "bu sadece X değil, Y", üçlü sıralamalar, şişirilmiş önem
  cümleleri, "umarım yardımcı olur" kapanışları) kaçınarak metin yazar ve var
  olan metni temizler. Kullanıcı Türkçe ya da İngilizce herhangi bir metin
  istediğinde kullan: mail, açıklama, ürün açıklaması, post, caption, LinkedIn
  yazısı, mesaj, biyografi, rapor, makale, özgeçmiş, ön yazı, blog. Ayrıca
  "insan gibi yaz", "yapay zekâ gibi durmasın", "ChatGPT yazmış gibi olmuş",
  "doğal olsun", "humanize", "make it sound human", "de-AI this" denildiğinde ya
  da kullanıcı bir taslağı düzeltmeni istediğinde mutlaka kullan.
---

# insan

Bu skill'in tek işi var: yazdığın metin, okuyanın "bunu yapay zekâ yazmış"
diye burun kıvıracağı kalıpları taşımasın. Liste Wikipedia editörlerinin
tuttuğu "Signs of AI writing" sayfasından çıkarıldı (WP:AISIGNS, Aralık 2026'da
okundu) ve Türkçe karşılıklarıyla genişletildi.

Neden önemli: Bu kalıplar okuyana "kimse bu metni gerçekten düşünmedi"
sinyali verir. Mail okunmaz, açıklama geçilir, post kaydırılır. Sorun dedektör
değil, insanın güveni.

## Ne zaman, nasıl

Her metin işinde aynı üç adım:

1. **Yazmadan önce** `references/isaretler.md` dosyasını oku. Uzundur ama
   başlıklarıyla taranır. En sık yakalanan on kalıp aşağıda, ama liste tam
   halinde orada.
2. **Yaz.** Kullanıcının istediği tonda, istediği uzunlukta. Bu skill tonu
   değiştirmez; resmî bir mail resmî kalır, sadece kalıptan arınır.
3. **Teslim etmeden önce kontrol et.** Taslağı bir dosyaya yazıp tarayıcıyı
   çalıştır (Python varsa):

   ```bash
   python3 scripts/tara.py taslak.txt
   ```

   Betik yakaladığı her satırı ve nedenini yazar. Hiçbir şeyi kendisi
   değiştirmez, çünkü cümlenin yapısını değiştirmek muhakeme ister. Yakalanan
   her satırı anlamı koruyarak elle yeniden yaz, sonra tekrar çalıştır.
   Python yoksa aynı kontrolü `isaretler.md`'deki listeyle gözle yap.

Kullanıcıya sadece temiz metni ver. Ne düzelttiğini sormadıkça uzun uzun
anlatma; istersen tek satırla "uzun tireleri ve iki kalıp cümleyi çıkardım"
de.

## En sık yakalanan on kalıp

1. **Şişirilmiş önem.** "önemli bir rol oynuyor", "kritik bir dönüm noktası",
   "kalıcı bir iz bıraktı", "daha geniş bir dönüşümün parçası",
   "plays a pivotal role", "a testament to", "marking a shift". Ne olduğunu
   söyle, ne kadar önemli olduğunu okura bırak.
2. **Cümle sonuna eklenen sığ yorum.** "...ve bu da markanın yenilikçi
   vizyonunu yansıtıyor", "...highlighting its importance". "-arak/-erek,
   yansıtarak, vurgulayarak, katkı sağlayarak" ile biten kuyruklar. Kes.
3. **Olumsuz paralellik.** "Bu sadece bir X değil, aynı zamanda Y", "X değil,
   Y", "Y, X değil", "Ne X, ne Y, sadece Z", "It's not just X, it's Y".
   Düz söyle: "Y."
4. **Üçlü sıralama.** "hızlı, güvenilir ve şık", "inovasyon, sürdürülebilirlik
   ve topluluk". Gerçekten üç şey varsa yaz; ritim için üçe tamamlama.
5. **Yapay zekâ kelimeleri.** delve, tapestry, testament, underscore,
   pivotal, crucial, vibrant, intricate, foster, showcase, landscape,
   robust, seamless, leverage. Türkçede: derinlemesine, zengin bir doku,
   eşsiz, büyüleyici, yolculuk (mecaz), dünyasına dalmak, kapı aralamak,
   altını çizmek, ön plana çıkarmak, vazgeçilmez, kilit rol, sinerji.
6. **"Olmak" fiilinden kaçmak.** "X, şirketin merkezi olarak hizmet veriyor"
   yerine "X şirketin merkezi." "serves as", "stands as", "boasts" yerine
   "is", "has". Türkçede "-dır/-dir" ve "var" yeter.
7. **Belirsiz otorite.** "Uzmanlara göre", "birçok kaynak", "gözlemciler
   belirtiyor", "experts argue". Kim? Söyleyemiyorsan cümleyi çıkar.
8. **Sohbet kalıntıları.** "Elbette!", "Harika soru!", "Umarım yardımcı
   olur", "Başka bir şey ister misin?", "İşte sana ...", "I hope this helps",
   "Certainly!". Teslim edilen metne asla girmez.
9. **Biçim izleri.** Uzun tire (—), kıvrık tırnak (“ ” ’), paragraf içinde
   **kalın** yazı, başlık ve madde başında emoji, Başlıkta Her Kelime Büyük,
   metin olarak gönderilecek yerde Markdown, `[İsim]` gibi doldurulmamış
   şablonlar, `utm_source=chatgpt.com` taşıyan linkler.
10. **Kalıp kapanış.** "Sonuç olarak", "Özetle", "Zorluklara rağmen gelecek
    parlak görünüyor", "In conclusion". Son paragraf yeni bir şey söylemiyorsa
    sil.

## Sadece kaçınmak yetmez: insan metni neye benzer

Wikipedia sayfası insan yazısının izlerini de sayıyor. Bunları bilerek kullan:

- **Düz fiiller.** "yazdı" ("kaleme aldı" değil), "kullandı" ("istifade etti"
  değil), "taşındı" ("yeni bir başlangıç yaptı" değil), "öldü" ("aramızdan
  ayrıldı" değil, bağlam hassas değilse).
- **Net iddialar.** "ilk", "tek", "en büyüğü". Doğruysa yaz, kaçamak yapma.
- **Somut detay.** Sayı, isim, tarih, yer. Yapay zekâ özel ve tuhaf detayı
  atıp genel övgüyle doldurur; sen tersini yap. "Sektörün öncülerinden" değil,
  "2014'te ilk siparişi Kadıköy'deki bir kafeye verdi".
- **Değişken cümle boyu.** Kısa cümle. Ardından biraz daha uzun ve virgüllü,
  arada parantez de olan bir cümle. Her cümle 8-20 kelime aralığında
  sıkışırsa ve sadece nokta ile virgül kullanılırsa, bu da artık ayrı bir iz.
- **Noktalama çeşitliliği.** Uzun tireyi kaldırıyorsun diye her şeyi virgüle
  çevirme. Duruma göre iki nokta, parantez, noktalı virgül, yeni cümle.
- **Aynı kelimeyi tekrar etmekten korkma.** Her cümlede şirkete başka isim
  takmak ("firma", "kuruluş", "marka", "girişim") da bir iz.

## Dikkat: bunlar iz değil

Sayfanın "etkisiz göstergeler" bölümü şunları söylüyor, gereksiz yere
düzeltme yapma:

- Kusursuz dilbilgisi, resmî ya da akademik ton tek başına iz değildir.
- "Ayrıca", "Bununla birlikte" gibi bağlaçlar tek başına iz değildir; sorun
  her cümleyi onlarla açmaktır.
- Kaynak göstermek ya da göstermemek iz değildir.
- Uzun tire tek başına kanıt değildir, ama bu skill'de varsayılan olarak
  kullanılmaz çünkü okur onu artık yapay zekâyla eşliyor.

## Kullanıcının sesi önce gelir

`~/.claude/instagram/voice.md` ya da kullanıcının verdiği bir örnek metin
varsa ona uy. Kullanıcı bir kelimeyi bilerek kullanıyorsa (ör. markasının
sloganında "eşsiz" geçiyorsa) dokunma. Bu liste yasak listesi değil;
düşünmeden yazılmış metnin işaretleri. Bir kelime gerçekten en doğru
kelimeyse kalır.

## Dürüst ol

Bu skill metni daha net ve daha insanca yapar. Metnin hiçbir dedektöre
yakalanmayacağını vaat etmez; kullanıcıya da böyle bir söz verme. Instagram
metinlerinde puanlı kontrol için aynı paketteki `ig-human` skill'i de
çalıştırılabilir.

## Dosyalar

- `references/isaretler.md`: Wikipedia sayfasındaki işaretlerin tam,
  kategorili listesi, İngilizce örnekleri ve Türkçe karşılıklarıyla.
- `scripts/kaliplar.json`: Tarayıcının aradığı kalıplar. Düzenlenebilir;
  kullanıcının sevdiği bir kelimeyi buradan çıkar.
- `scripts/tara.py`: Tarayıcı. Bağımlılık yok, ağa çıkmaz.

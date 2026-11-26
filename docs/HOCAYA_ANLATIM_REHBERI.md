# EXIT_0 üzerinden karar destek sistemlerini öğrenme ve sunma rehberi

## Önce oyundaki yerini bil

**Sen Katılımcı 07’sin.** Selin, Aras, Ece, Kerem, Deniz ve Lara senin altı yol arkadaşın. Ekrandaki “6/6 kişi yanında” ifadesi altısını sayıyor. Seninle birlikte yedi kişisiniz. Simülasyonda hangi yolu izleyeceğinize, kimin için bekleyeceğinize ve sevki nasıl tamamlayacağınıza sen karar veriyorsun.

**AEGIS**, hikâyede tahliye tatbikatını çalıştıran sistem. **EDEN**, bu tatbikatta seçeneklerini değerlendiren karar destek sisteminin adı. **EXIT_0**, projenin adı ve hikâye içinde anlamını sonradan öğrendiğin acil sonlandırma prosedürü. Ekrandaki yıldız, EDEN’in o anda açık olan seçenekler arasında en yüksek puanı verdiği seçimi gösteriyor.

İlk kez okuyorsan şu üç sahneyi aklında tut. **İlk odada** birkaç amaç birbiriyle yarışıyor. **Okul zilinde** ne olacağının olasılığını bilmiyorsun. **Şehirde** ise model sana olasılık veriyor. Üçünde de soru “Ne seçmeliyim?” ama elindeki bilgi değiştiği için kullandığın matematik de değişiyor.

## Karar destek sistemi ne işe yarar?

Bir afet tatbikatında en hızlı yol, ekibi en iyi koruyan yol olmayabilir. Biraz beklemek bilgi kazandırabilir ama zaman harcatır. Bu yüzden “en iyi karar” diyebilmek için önce hangi amaçları önemsediğini ve elinde hangi bilgilerin olduğunu söylemen gerekir. **Karar destek sistemi (KDS)** veriyi ve karar modelini bir araya getirerek bu karşılaştırmayı yapmana yardımcı olur. Oyuncu öneriyi kabul edebilir veya kendi gerekçesiyle başka bir seçim yapabilir.

| Ders kavramı | Günlük karşılığı | EXIT_0 örneği |
| --- | --- | --- |
| Karar verici | Son seçimi yapan kişi | Katılımcı 07, yani oyuncu |
| Amaç | Ulaşmak istediğin sonuç | Ekibi mümkün olduğunca güvenli biçimde tahliye etmek |
| Alternatif | Seçebileceğin eylem | İlk odada hemen ilerlemek veya çantayı araştırmak |
| Ölçüt / kriter | Alternatifi hangi yönden değerlendirdiğin | Güvenlik, zaman verimliliği, grup bütünlüğü |
| Ağırlık | Bir ölçütün diğerlerine göre önemi | Olağan sahnelerde güvenliğin ağırlığı yaklaşık %31, zamanınki %6 |
| Kısıt | Bir seçeneği uygulamak için gereken şart | Çantayla tedavi seçeneği ilk yardım kiti gerektirir |
| Doğal durum | Sen seçim yaptıktan sonra karşılaşabileceğin koşul | Şehirde statik dalgasının hızla çökmesi |
| Getiri | Bir alternatif ile bir doğal durum birleştiğinde modele verilen değer | İletişim kulesi rotasının hızlı çöküşteki getirisi 70 puan |
| Sonuç | Seçimin oturumda fiilen değiştirdiği şey | Çantayı araştırınca envantere kit ve fener eklenmesi |

**Önemli ayrım:** Bir yolun *güvenlik puanı* ile panelde görünen *sağlığın* farklı şeyleri ölçer. Güvenlik puanı EDEN’in seçenekleri karşılaştırırken kullandığı girdidir. Sağlık ise oyuncunun o anki durumudur. TOPSIS yakınlık puanı da ayrı bir değerdir. Örneğin 0,72 yakınlık, yüzde 72 hayatta kalma olasılığı anlamına gelmez.

Ders slaydındaki karar sürecini oyunda tek turda görebilirsin. Önce sahneyi ve kanıtları okuyarak **veri toplarsın**. Model açık alternatifleri karşılaştırır. Sen **seçim** yaparsın. Oyun seçimin etkilerini **uygular**. Sonra ekip durumunu ve karar geçmişini inceleyerek sonucu **izlersin**. Ders bağlantısı için slayt 11, 19 ve 21’e bak.

## Başlangıç sorusu ne demek? Hurwicz ve α

Başlangıç ekranındaki uzun ifadenin günlük Türkçesi şu: **“Bir kararın iyi ve kötü sonuçlarını biliyorsun, ama hangisinin gerçekleşme ihtimalinin yüksek olduğunu bilmiyorsun. Karşılaştırmada iyi sonuca ne kadar ağırlık verelim?”**

**α (alfa)** iyi sonuca verilen ağırlık. Kötü sonucun ağırlığı **1 − α**. Bu ayar oturumunda saklanır ve okul zili sahnesindeki Hurwicz hesabında kullanılır. Oyunun zorluğunu, olayların gerçekleşme olasılığını veya karakterinin cesaretini ayarlamaz. Slayt 75–76’daki kazanç odaklı hesabı kullanıyoruz.

**Hurwicz puanı = α × en iyi getiri + (1 − α) × en kötü getiri.** Her seçenek için ayrı hesaplanır ve en yüksek puan önerilir. Sahnedeki olası koşullar zararsız bir görüntü hatası, tehdit oluşturan bir artık veya mekânsal kaymadır. Hangi koşulun ne sıklıkta yaşanacağı belirtilmediği için bu hesapta olasılık kullanmıyoruz.

| Okul zilindeki seçim | En kötü | En iyi | İhtiyatlı α = 0,25 | Dengeli α = 0,50 | İyimser α = 0,75 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hareketsiz kal | 40 | 90 | 52,50 | **65,00** | **77,50** |
| Merdivenlere koş | 30 | 70 | 40,00 | 50,00 | 60,00 |
| Sınıfa sığın | 50 | 75 | **56,25** | 62,50 | 68,75 |
| Figüre yaklaş | 10 | 85 | 28,75 | 47,50 | 66,25 |

**Neden öneri değişti?** Sınıfa sığınmanın en kötü sonucu 50, hareketsiz kalmanınki 40. İhtiyatlı oyuncu düşük sonuca %75 ağırlık verdiği için sığınmak öne geçiyor. Dengeli oyuncuda hareketsiz kalmanın 90 puanlık en iyi sonucu daha fazla ağırlık kazanıyor. Hesap (90 + 40) / 2 = 65. Sığınmak aynı ayarda (75 + 50) / 2 = 62,5 alıyor. Yalnızca tercih değişti, sahne verileri aynı kaldı. Dengeli ve iyimser oyuncularda ise puanlar değişse de birinci seçenek aynı.

## İlk oda neden TOPSIS kullanıyor?

İlk odada alternatifleri altı ölçüte göre aynı anda karşılaştırıyorsun. Bir seçenek hızlı, diğeri daha güvenli. Bu, **çok kriterli karar verme** problemidir. Projede iki yöntem birbirini tamamlar. **AHP** ölçütlerin göreli önemini belirler. **TOPSIS** bu ağırlıklarla eylemleri sıralar. Ders slaytında AHP 29’dan, TOPSIS 38’den itibaren anlatılıyor.

| İlk odadaki ölçüt | Hemen ilerle | Çantayı araştır | Ağırlık | Tercih edilen yön |
| --- | ---: | ---: | ---: | --- |
| Güvenlik | 70 | 80 | %31,41 | Yüksek |
| Bilgi kazanımı | 40 | 80 | %17,56 | Yüksek |
| Kaynakları koruma | 85 | 95 | %9,74 | Yüksek |
| Grup bütünlüğü | 90 | 70 | %14,86 | Yüksek |
| Zaman verimliliği | 80 | 40 | %6,42 | Yüksek |
| Tehlikeye maruz kalma | 30 | 20 | %20,00 | Düşük |

**AHP nasıl çalışıyor?** Örneğin “Güvenlik ile zaman verimliliğini karşılaştırırsam hangisi ne kadar önemli?” diye soruyoruz. Bu tercihler ikili karşılaştırma matrisine yazılıyor. Kod matrisin başat özvektöründen toplamı 1 olan ağırlıkları üretiyor. Tutarlılık oranı **CR ≈ 0,014**, kullanılan 0,10 eşiğinin altında. Bu, matristeki tercihlerin kendi içinde tutarlı olduğunu gösterir. Puanların gerçek bir afet için doğrulandığını göstermez.

**TOPSIS nasıl çalışıyor?** Önce puan sütunlarını normalize ederek karşılaştırılabilir hâle getiriyor, sonra her sütunu ağırlığıyla çarpıyor. Fayda ölçütlerinde yüksek, maliyet ölçütünde düşük değerlerden ideal bir profil oluşturuyor. Ters yöndeki değerler de en elverişsiz profili oluşturuyor. Her seçenek için iki profile uzaklık hesaplanıyor. İyi profile yakın, elverişsiz profilden uzak seçenek daha yüksek yakınlık puanı alıyor.

**Oyunda çıkan sonuç:** Çantayı araştırmak **0,7223**, hemen ilerlemek **0,2777**. Çantayı araştırmak güvenlik, bilgi, kaynak ve tehlikeye maruz kalma açısından avantajlı. Hemen ilerlemek zaman ve grup bütünlüğünde üstün. İki seçeneğin bu artı ve eksilerini göstermek, hocaya önerinin nedenini anlatmanın en kısa yoludur.

Finalde **aynı TOPSIS mantığı** yeni bir karar problemi için kullanılır. Olağan sahnelerdeki altı ölçüt yerine hayatta kalma, grubu koruma, kimlik kesinliği, sistem kararlılığı, etik maliyet ve başarısızlık riski değerlendirilir. Son ikisi maliyettir. Finalin varsayılan ağırlıkları ayrıca tanımlanmıştır.

## Şehirde neden Hurwicz yerine beklenen değer var?

Dersin terminolojisinde **belirsizlikte** doğal durumların olasılıkları bilinmez. **Risk altında** ise bu olasılıklar modele verilir. Şehir sahnesinde kararlı geçiş penceresine 0,50, hızlı çöküşe 0,30, artık müdahalesine 0,20 atanmış. Bunlar tatbikat varsayımlarıdır. **Beklenen değer**, her durumdaki getiriyi o durumun olasılığıyla çarpıp toplar. Ders bağlantısı slayt 85–86.

İletişim kulesi rotasının getirileri sırasıyla 65, 70 ve 60. Dolayısıyla **0,50 × 65 + 0,30 × 70 + 0,20 × 60 = 65,5**. Sığınak rotası 61,5, resmî tabela rotası 59 ve kestirme 56,5 alıyor. Kestirmenin kararlı geçişteki getirisi 95 ile çok yüksek, fakat hızlı çöküşte 10’a düşüyor. EDEN bu yüzden iletişim kulesini öneriyor. Seçimi uygularsan tanımlı hikâye etkisi çalışır ve telsizi alırsın. 65,5 sayısı senin envanterine ya da sağlığına eklenmez.

## Kanıt bulunca ne değişiyor? Bayes

Okuldaki haritada oklar çelişiyor. Bu gözlem “yönlendirme sisteminde hata olabilir” açıklamasını daha inandırıcı kılıyor. **Bayes**, yeni gözlemin farklı açıklamalar altında ne kadar beklenir olduğuna bakarak önceki olasılıkları günceller. Başlangıçtaki dağılıma *önsel*, kanıt geldikten sonraki dağılıma *güncellenmiş olasılık* denir. Ders bağlantısı slayt 89–90.

Harita ilk kanıtınsa, sistem hatasının önsel olasılığı **%10**. Sistem hatası varsa bu çelişkili haritayı görme olasılığına model **%80** vermiş. Hesapta önce 0,10 × 0,80 = 0,08 bulunur. Beş açıklamanın benzer çarpımlarının toplamı 0,345’tir. Yeni olasılık **0,08 / 0,345 ≈ %23,19** olur. Hipotez güçlendi ama kesinleşmedi. Önceden başka kanıt topladıysan başlangıç dağılımın farklı olacağından ekranda farklı sonuç görebilirsin.

Kanıtın ikinci bir işi daha olabilir. Mesela yedi kişinin dış ekibe devri için doğrulanmış nöbetçi çağrısı, ilk yatak listesi, imzalı izinler ve saat farkı kaydı gerekir. Bunlardan biri eksikse seçenek kilitli kalır. Bu **uygunluk kuralıdır**. Önce uygulanabilir seçenekler belirlenir, sonra EDEN bunları sıralar. Yüksek puan, eksik izni tamamlamaz.

## EDEN ekranındaki diğer kavramlar

| Ekrandaki ifade | Hangi soruya cevap veriyor? | Oyundan örnek |
| --- | --- | --- |
| Model güveni | Sistem eldeki bilgi ve kanıt miktarına göre ne kadar güven bildiriyor? | Bilgi düzeyi ve kanıt sayısından üretilen bir gösterge. Gerçekte ölçülmüş doğruluk oranı değildir. |
| Duyarlılık analizi | Ölçütlere başka ağırlıklar verirsem sıralama değişir mi? | Bir TOPSIS sahnesinde zamanı daha önemli sayıp iki sıralamayı karşılaştırırsın. Slayt 25. |
| What-If / “Ya şöyle yapsaydım?” | O sırada başka bir seçim yapsaydım ilk sonuç ne olurdu? | Karar geçmişinden ilk odaya dönüp çantayı almakla hemen ilerlemenin süre ve envanter farkına bakarsın. Hesap kayıtlı karar öncesi durumla yapılır. |
| Pişmanlık puanı | Seçtiğim alternatifin model puanı, önerilenin ne kadar altında? | İlk odada hemen ilerlersen 0,7223 − 0,2777 = **0,4446**. Bu, model içindeki puan farkıdır. |
| Final raporu | Hangi kararları verdim ve ekipte ne oldu? | Tahliye sayısı, ekip üyelerinin durumu, karar geçmişi ve öneriye uyum birlikte görülebilir. |

Ders slaydındaki **pişmanlık kriteri** ile projedeki **karar sonrası pişmanlık kaydı** aynı hesabı ifade etmez. Slayt 78–82’de her doğal durum için fırsat kaybı matrisi kurulur ve bir seçim kuralı elde edilir. EXIT_0 ise karar verildikten sonra aynı sahnede seçilen puanın en yüksek uygulanabilir puandan farkını günlüğe yazar. Hurwicz getirisi ile TOPSIS yakınlığı farklı ölçeklerde olduğundan farklı sahnelerin puan farklarını karşılaştırırken yöntemi de söyle.

## Yazılımda bir düğmeye basınca ne oluyor?

1. **React arayüzü** seçtiğin eylemin kimliğini FastAPI’ye gönderir. Sunucu seçimin mevcut sahneye ait olup olmadığını ve gereken eşya ya da kanıtın bulunup bulunmadığını kontrol eder.
2. **Karar motoru** o sahnenin yöntemini ve açık seçenekleri kullanıp sıralamayı hesaplar. Normal TOPSIS’te AHP ağırlıklarını, zil sahnesinde oturumdaki α’yı, şehirde durum olasılıklarını okur.
3. **Hikâye motoru** seçtiğin eylemin etkilerini uygular. Süre, kaynak, grup bütünlüğü, ekipman, kanıt veya karakter durumu değişebilir. Örneğin hastanede bırakılan Aras gruptan ayrı kaydedilir. Rampada onu alırsan gruba döner ama yaralı kalır.
4. **SQLite** karardan önceki ve sonraki durumu, oyuncunun seçimini, EDEN önerisini ve puanları kaydeder. Ortak sahne tanımları bütün oyuncularca paylaşılırken her oyuncunun eşyaları ve geçmişi kendi oturumuna bağlıdır.

Dersin **veri yönetimi** bileşenini SQLite ve 13 tablo, **model yönetimi** bileşenini Python’daki karar yöntemleri, **kullanıcı arayüzünü** React ekranları temsil eder. Sistemi sınıflandırman istenirse “Birden fazla matematiksel modelle çalışan, oturum verisini kullanan, model ağırlıklı bir KDS” diyebilirsin.

**Kodda göstereceğin yerler:** [Sahne puanları ve seçim etkileri](../backend/app/seed/scenes.json), [yöntemi seçen karar motoru](../backend/app/services/decision_engine.py), [Hurwicz hesabı](../backend/app/services/hurwicz.py), [kararın kaydedilmesi](../backend/app/services/story_engine.py) ve [veritabanı modelleri](../backend/app/models.py). Sekiz sonun ve 13 tablonun ayrıntıları [hikâye ve veritabanı rehberinde](HIKAYE_VE_VERITABANI.md).

## Ders projesi olarak yeterli mi?

**Ders slaydının 2. ve 3. sayfalarındaki ölçütlere göre, KDS yöntemlerini uygulama ve açıklama açısından proje yeterli kapsamda.** Karar verici, alternatifler, ölçütler, ağırlıklar, matematiksel model, çalışan yazılım ve izlenebilir sonuçlar somut olarak gösterilebiliyor. Dersin gerçek dünya problemi beklentisine karşılık gelen kısım, kısıtlı zaman ve kaynakla ekip tahliyesini planlamak. Hikâyedeki bilinç kopyaları ve Çıkış 0 bu problemi anlatmak için kullanılan kurgu.

Savunmada sınırı açık koy: Alternatiflerin puanları, tehdit olabilirlikleri ve şehir olasılıkları **sentetik**. Matematiksel hesaplar ve oyun akışı test edildi. Bu testler gerçek afette hangi yolun daha güvenli olduğunu doğrulamaz. Slayt 3, sınırları belirtildiğinde sentetik veriye izin veriyor. Etik tartışma için de sevk sahnesini kullanabilirsin: Hızlı seçenek iki kişinin yaşam desteğini kesiyor. Modelde zamana hangi ağırlığı verdiğinin kimleri etkilediğini bu örnek görünür kılıyor.

## Hocaya nasıl anlatabilirsin?

**Bir dakikalık giriş**

> Hocam, EXIT_0’da oyuncu yedi kişilik bir tahliye ekibinin kararlarını veriyor. EDEN ise karar destek sistemimizin adı. İlk odada hemen çıkmak süre kazandırıyor, çantayı araştırmak ise güvenlik ve bilgi açısından daha avantajlı. Sistem bu ölçütleri AHP ile ağırlıklandırıp seçenekleri TOPSIS ile sıralıyor. Okul zili sahnesinde hangi olayın ne kadar olası olduğunu bilmiyoruz. Bu kez oyuncunun başlangıçta seçtiği iyimserlik katsayısıyla Hurwicz hesabı yapıyoruz. Şehirde olasılıklar verildiği için beklenen değere geçiyoruz. Son seçimi oyuncu yapıyor. Sonra hangi öneriyi aldığını ve seçiminin sonucunu karar geçmişinde inceleyebiliyor.

**Üç sahnelik prova**

1. Başlangıçta **İhtiyatlı** seç. İlk odada EDEN’i aç. “Çanta daha yavaş ama güvenlik ve bilgi ağırlıkları nedeniyle birinci” de. Öneriyi seçmek zorunda olmadığını göster.
2. Okulda **haritayı incele**. Kanıtlar ekranında sistem hatası hipotezini bul. Ardından okul zili sahnesinde “İhtiyatlı seçtiğim için sınıfa sığınmanın en kötü sonucuna daha fazla ağırlık veriliyor” de. Yukarıdaki tabloda dengeli oyuncunun neden başka öneri alacağını göster.
3. Şehre ulaştığında iletişim kulesinin **65,5** puanını açıkla. “Burada artık üç doğal duruma olasılık verdik, o yüzden belirsizlik tutumum yerine olasılıklarla hesap yapıyorum” diyerek iki yöntemi bağla.

**Kendini dene.** Hocan “EDEN çantayı önerdi ama ben hemen çıktım, sistem başarısız mı oldu?” derse ne dersin? Oyuncu zamanı modelden daha çok önemsemiş olabilir. Sistem kendi varsayımlarına göre öneri üretmiş, oyuncu tercihini kullanmış ve sonuç kayıt altına alınmıştır. Bunu kendi cümlenle açıklayabiliyorsan projenin temel fikrini anlamışsın.

# Akademik Prompt Mühendisliği — Temel Teknikler

## Rol ve Persona Atama
Modele net bir uzman kimliği ver. "Sen makine öğrenmesi alanında yayın yapan bir
araştırmacısın ve hakemli dergi standartlarında yazıyorsun" gibi bir çerçeve, çıktının
akademik tonunu ve terminoloji tutarlılığını ciddi ölçüde yükseltir. Personayı alana
özgü tut: alan, deneyim seviyesi ve yazım standardını birlikte belirt.

## Görev ve Kapsam Netliği
Görevi tek cümlede tanımla, sonra kapsamı sınırla. Hangi bölümün yazılacağını (giriş,
literatür, yöntem, bulgular, tartışma, sonuç) ve hangi bölümün YAZILMAYACAĞINI açıkça
söyle. Kapsam-dışı talimatı ("yöntem bölümüne girme") modelin konudan sapmasını engeller.

## Bağlam Sağlama
Modele tezin/makalenin konusunu, kullanılan yöntemi, veri setini ve ana katkıyı kısaca
ver. Bağlam ne kadar somutsa çıktı o kadar isabetli olur. Genel bir istek yerine
"DANN ve BiLSTM-Attention ile çapraz-tür IMU davranış tanıma" gibi spesifik bağlam ver.

## Çıktı Formatını Zorlama
Beklenen formatı açıkça belirt: paragraf sayısı, alt başlık kullanılıp kullanılmayacağı,
APA/IEEE atıf stili, kelime sınırı. "300-350 kelime, alt başlık olmadan, akıcı akademik
paragraf" gibi format kısıtları tutarlılık sağlar. XML/markdown etiketleriyle bölümleri
ayırmak da modele net sinyal verir.

## Ton ve Dil Tutarlılığı
Akademik tonu açıkça iste: nesnel, üçüncü tekil veya edilgen çatı, abartısız iddialar.
Dili sabitleyin (Türkçe ya da İngilizce) ve terminolojinin tutarlı kalmasını isteyin.
Türkçe akademik yazımda devrik cümle ve gereksiz birinci tekil şahıstan kaçınmasını söyle.

## Adım Adım Düşünme (Chain-of-Thought)
Argüman kurması gereken bölümlerde (tartışma, yöntem gerekçesi) modelden önce mantığı
adım adım kurmasını, sonra paragrafı yazmasını iste. Bu, savların gerekçelendirilmesini
güçlendirir. "Önce iddiayı, sonra kanıtı, sonra yorumu sırala" gibi bir iskelet ver.

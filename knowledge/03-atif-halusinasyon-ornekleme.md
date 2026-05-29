# Atıf Disiplini, Halüsinasyon Önleme ve Örnekleme

## Kaynak Uydurmayı Önleme
Akademik promptlarda en kritik kural: model kaynak uydurmamalı. Prompt'a açıkça
"yalnızca sana sağladığım kaynakları kullan, var olmayan referans, DOI veya sayfa
numarası üretme; emin değilsen [KAYNAK GEREKLİ] etiketi koy" talimatı ekle. Bu,
sahte atıf riskini büyük ölçüde azaltır.

## Atıf Stili Tutarlılığı
Atıf stilini (APA 7, IEEE, Chicago) en başta sabitle ve metin içi atıf formatını
örnekle göster. Karışık stil, hakem sürecinde ilk göze çarpan kusurlardandır. Türkçe
tezlerde YÖK/üniversite şablonuna uygunluğu da belirt.

## Few-Shot Örnekleme
Modelin tonu yakalaması için 1-2 örnek paragraf ver ("şu üslupta yaz"). Few-shot,
özellikle belirli bir derginin veya danışmanın yazım tarzını taklit etmede etkilidir.
Örnekleri pozitif (böyle yaz) ve negatif (böyle yazma) olarak ikiye ayırmak daha nettir.

## Yapay Metni Doğallaştırma (Humanizing)
AI üretimi metnin tespitini azaltmak ve akıcılığı artırmak için: cümle uzunluğunu
çeşitlendir, kalıplaşmış geçiş ifadelerinden kaçın ("Sonuç olarak", "Bununla birlikte"
aşırı kullanımı), her paragrafta tek ana fikir tut. Modelden "robotik liste tonundan
kaçın, akademik ama akıcı bir anlatı kur" istemek işe yarar.

## Sınırlılıkları Belirtme
İyi bir akademik prompt, modelden çalışmanın sınırlılıklarını ve gelecek çalışma
önerilerini dürüstçe yazmasını da ister. Bu, metnin bilimsel olgunluğunu artırır ve
hakem itirazlarını önceden karşılar.

## Çıktıyı Kendi Kendine Kontrol Ettirme
Prompt'un sonuna bir öz-denetim adımı ekle: "Yazdıktan sonra şunları kontrol et:
atıflar tutarlı mı, iddialar kanıtlı mı, ton akademik mi, kapsam dışına çıkıldı mı?"
Bu, tek geçişte kalite kontrolü sağlar.

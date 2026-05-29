# Tez ve Makale Bölümlerine Özel Prompt Desenleri

## Literatür Taraması Promptları
Modelden mevcut çalışmaları kronolojik veya tematik gruplayarak sentezlemesini iste,
sadece sıralamasını değil. "Şu çalışmaları tema bazında grupla, her grupta yöntem
farklarını ve boşlukları vurgula" deseni daha analitik bir tarama üretir. Kaynak
uydurmasını engellemek için "yalnızca sana verdiğim kaynakları kullan" kısıtı ekle.

## Yöntem (Methodology) Promptları
Yöntem bölümü için tekrarlanabilirliği vurgula: model mimarisi, hiperparametreler,
veri ön işleme, deney kurgusu net olmalı. "Üçüncü bir araştırmacının tekrarlayabileceği
düzeyde detay ver ama gereksiz tekrara girme" talimatı dengeyi kurar. Eğitim aşamalarını
(ör. transfer learning → domain adaptation → fine-tuning) sıralı anlatmasını iste.

## Bulgular ve Tartışma Promptları
Bulgularda sayıları yorumsuz sun, tartışmada yorumla — bu ikisini ayır. "Bulgular
bölümünde sadece sonuçları raporla, yorumu tartışmaya bırak" deseni klasik bir hatayı
önler. Tartışmada bulguları literatürle karşılaştırmasını ve sınırlılıkları dürüstçe
belirtmesini iste (Macro-F1 0.356'dan 0.711'e gibi metrik gelişimlerini bağlamlandır).

## Özet ve Abstract Promptları
Abstract için yapısal şablon ver: problem, yöntem, ana bulgu, katkı. Kelime sınırını
(genelde 150-250) ve tek paragraf kısıtını belirt. "Jargonu minimumda tut, ilk cümlede
problemi netleştir" talimatı okunabilirliği artırır.

## Yeniden Yazma ve Akademikleştirme
Hazır bir metni akademikleştirmek için modelden anlamı korumasını ama tonu, bağlaçları
ve cümle yapısını akademik standarda çekmesini iste. "İddiaları abartma, kanıta dayanmayan
genelleme yapma" kısıtı güvenilirliği korur.

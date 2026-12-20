# RainCast AI · 21 il

Türkiye’nin yedi coğrafi bölgesinden üçer il seçildi. 2020–2025 arşivinde il başına 2.192 günlük kayıt var. Canlı harita 81 il merkezini gösterir. Masaüstü uygulaması, 21 il ile eğitilen modeli kullanır.

## Windows’ta çalıştırma

1. ZIP dosyasını yeni bir klasöre çıkarın. Mevcut projenizin üzerine açmayın.
2. Python 3.12 yüklüyse `Baslat.cmd` dosyasını açın. İlk çalıştırmada paketleri yerel `.venv` klasörüne indirmek için internet gerekir.
3. Tahmin ekranında hava değerlerini elle girin veya şehir aramasıyla doldurun. Canlı harita ve şehir araması internet gerektirir. Model pakette hazırdır.

## Şehirler

| Bölge | İlk şehir | Eklenen iki şehir |
| --- | --- | --- |
| Marmara | İstanbul | Bursa, Edirne |
| İç Anadolu | Ankara | Konya, Kayseri |
| Ege | İzmir | Muğla, Afyonkarahisar |
| Akdeniz | Antalya | Adana, Isparta |
| Karadeniz | Trabzon | Samsun, Bolu |
| Doğu Anadolu | Erzurum | Van, Malatya |
| Güneydoğu Anadolu | Diyarbakır | Şanlıurfa, Gaziantep |

İl merkezlerinin koordinatları `src/weather_api.py` içindeki mevcut harita listesinden alınır. Gruplar `src/coverage21.py` dosyasındadır. İller, farklı bölgelerdeki kıyı ve iç kesimlerden örnekler sağlayacak şekilde seçildi. İl bazındaki ölçümler tüm il sınırlarını temsil etmez.

## Veri ve model

- `data/turkey_weather_dataset.csv` ilk yedi ilin 15.344 kaydını saklar. `data/turkey_weather_21.csv` bu kayıtlarla yeni 14 ilin 30.688 kaydını birleştirir. Toplam 46.032 satırda eksik değer veya yinelenen il ve tarih çifti yoktur.
- Günlük toplam yağış 0,2 mm’yi geçtiğinde hedef değişken 1 olur. Model 18 özellik kullanır. Şehir adı ve bölge bilgisi sınıflandırıcıya girdi olarak verilmez.
- Random Forest, Extra Trees, Gradient Boosting, HistGradientBoosting ve MLP tahminleri ağırlıklı olasılık ortalamasıyla birleştirilir. HistGradientBoosting için ağırlık 3, diğer her model için 2’dir.
- [Open-Meteo tarihsel hava verileri](https://open-meteo.com/en/docs/historical-weather-api) [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) kapsamında kullanıldı. Ham günlük verilerde sütun adları standartlaştırıldı. Arşivde güneş ışınımından yaklaşık UV değeri türetildi. Canlı arayüz Open-Meteo tarafından verilen UV indeksini kullanır.

## Aynı test kümesinde karşılaştırma

İki modeli aynı yöntemle yeniden eğittik. 2020–2024 verilerinde her turda bir takvim yılını dışarıda bırakarak beş katlı çapraz doğrulama yaptık. Karar eşiklerini yalnızca bu yıllarda seçtik. Böylece 2025 verisi model ve eşik seçiminden ayrı kaldı.

2025’te 21 il için aynı 7.665 örnekte doğruluk %86,84 düzeyinden %87,03 düzeyine geldi ve 0,20 yüzde puan arttı. Yeni illerdeki ve ilk yedi ildeki sonuçlar aşağıdadır. F1 yağışlı günleri ölçer.

| 2025 test grubu | Kayıt | 7 il doğruluk | 21 il doğruluk | 7 il ROC AUC | 21 il ROC AUC | 7 il F1 | 21 il F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 21 ilin tamamı | 7.665 | %86,84 | %87,03 | 0,9351 | 0,9381 | 0,7477 | 0,7535 |
| İlk 7 il | 2.555 | %86,73 | %86,61 | 0,9388 | 0,9375 | 0,7711 | 0,7711 |
| Yeni 14 il | 5.110 | %86,89 | %87,24 | 0,9333 | 0,9386 | 0,7339 | 0,7431 |
| İstanbul | 365 | %81,10 | %80,82 | 0,8990 | 0,9000 | 0,7336 | 0,7445 |
| Bursa | 365 | %85,75 | %86,03 | 0,9162 | 0,9205 | 0,7547 | 0,7671 |
| Edirne | 365 | %81,37 | %84,38 | 0,8814 | 0,9052 | 0,6937 | 0,7324 |
| Ankara | 365 | %83,56 | %83,56 | 0,9132 | 0,9210 | 0,6774 | 0,6774 |
| Konya | 365 | %87,40 | %88,77 | 0,9340 | 0,9363 | 0,6849 | 0,7211 |
| Kayseri | 365 | %87,12 | %87,12 | 0,9516 | 0,9513 | 0,7403 | 0,7374 |
| İzmir | 365 | %88,77 | %89,04 | 0,9434 | 0,9460 | 0,6917 | 0,7101 |
| Muğla | 365 | %90,96 | %92,33 | 0,9651 | 0,9687 | 0,7898 | 0,8272 |
| Afyonkarahisar | 365 | %84,66 | %84,66 | 0,9230 | 0,9288 | 0,6923 | 0,6782 |
| Antalya | 365 | %88,77 | %90,14 | 0,9440 | 0,9449 | 0,7389 | 0,7662 |
| Adana | 365 | %84,66 | %85,21 | 0,9016 | 0,9280 | 0,6744 | 0,6860 |
| Isparta | 365 | %88,49 | %88,49 | 0,9401 | 0,9434 | 0,7500 | 0,7439 |
| Trabzon | 365 | %87,67 | %87,12 | 0,9539 | 0,9525 | 0,8849 | 0,8828 |
| Samsun | 365 | %81,37 | %80,55 | 0,9028 | 0,9117 | 0,7914 | 0,7881 |
| Bolu | 365 | %85,75 | %84,66 | 0,9416 | 0,9388 | 0,8169 | 0,8069 |
| Erzurum | 365 | %86,30 | %84,11 | 0,9404 | 0,9334 | 0,7899 | 0,7411 |
| Van | 365 | %88,22 | %87,67 | 0,9111 | 0,9152 | 0,7394 | 0,7273 |
| Malatya | 365 | %88,77 | %89,32 | 0,9504 | 0,9588 | 0,6306 | 0,6549 |
| Diyarbakır | 365 | %90,96 | %91,51 | 0,9530 | 0,9597 | 0,7179 | 0,7350 |
| Şanlıurfa | 365 | %90,96 | %91,23 | 0,9677 | 0,9670 | 0,6207 | 0,6522 |
| Gaziantep | 365 | %90,96 | %90,96 | 0,9735 | 0,9741 | 0,6857 | 0,7080 |

21 ilin verileriyle yapılan çapraz doğrulamada model %85,95 doğruluğa ulaştı. Karar eşiği 0,515 olarak belirlendi. Test sonrasında masaüstü uygulaması için model altı yılın tamamında yeniden eğitildi ve `models/rain_model_21.pkl` dosyasına kaydedildi.

**Sonuçların kapsamı.** Ölçümler geçmişte aynı güne ait hava değişkenlerinden yağış sınıflandırma başarısını gösterir. Ertesi güne yönelik gerçek zamanlı tahmin başarısını ölçmek için tahmin yayımlandığı andaki girdileri daha sonra gerçekleşen yağışla karşılaştırmak gerekir. Veride yer almayan 60 il için ayrı başarı ölçümü yapılmadı.

[Veri incelemesi](docs/EDA_REPORT.md) ve [ayrıntılı test sonuçları](docs/metrics_21.json) pakete dahildir.

![Bölgelere göre yağış ve veri kalitesi](docs/eda_overview.png)

## Komut satırı

Aşağıdaki komutları proje klasöründe, Python 3.12 ile oluşturulmuş ve bağımlılıkların yüklendiği ortamda çalıştırabilirsiniz.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.eda
.\.venv\Scripts\python.exe -m src.train_model --jobs 3
.\.venv\Scripts\python.exe app.py
```

Arşivi yeniden indirmek isterseniz `python -m src.fetch_dataset` komutu ilk yedi ili korur, yeni 14 ili indirir ve doğrulanmış sonuçları ayrı CSV’ye yazar. Geçici veriler `data/.archive21` klasöründe tutulur. Yeniden indirme sonrasında analiz ve eğitim komutlarını tekrar çalıştırın. Yeniden eğitim bu kopyadaki 21 illik modeli ve sonuç raporunu günceller. MLflow kaydı için isteğe bağlı olarak `mlflow` paketini kurup eğitim komutuna `--mlflow` ekleyebilirsiniz.

## Önceki sürüm

[7 illik sürümün teknik raporu](docs/RainCast_AI_Teknik_Rapor.pdf), [eski arayüz görüntüsü](docs/dashboard.png) ve `models/rain_model.pkl` önceki sürüme aittir. Güncel model `models/rain_model_21.pkl` dosyasındadır. İki sürümü karşılaştırmak için yukarıdaki tabloda aynı test dönemi ve aynı iller kullanıldı.

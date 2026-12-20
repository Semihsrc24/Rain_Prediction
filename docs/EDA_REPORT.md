# 📊 Exploratory Data Analysis (EDA) & Data Quality Report

Weather data from [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

![EDA Overview](eda_overview.png)

## 1. Dataset Overview

- **Primary Dataset:** `data/turkey_weather_21.csv`
- **Records:** `46,032` daily meteorological observations
- **Geographic Coverage:** `21` cities representing all 7 geographical regions of Türkiye
- **Time Span:** `2020-01-01` → `2025-12-31` (6 full years)
- **Target Definition:** Binary rain classification (`Precipitation > 0.2 mm` → `1`, else `0`)
- **Class Balance:** `31,322` No Rain (`68.04%`) vs `14,710` Rain (`31.96%`)

## 2. Data Quality & Integrity Audit

| Check | Result | Status |
| :--- | :--- | :---: |
| Missing values (core features) | `0` | ✅ Clean |
| Exact duplicate rows | `0` | ✅ Clean |
| Duplicate `(city, date)` keys | `0` | ✅ Clean |
| Inverted temperatures (`Min > Max`) | `0` | ✅ Clean |
| Out-of-range Cloud Cover (`<0` or `>100%`) | `0` | ✅ Clean |
| Out-of-range Humidity (`<0` or `>100%`) | `0` | ✅ Clean |
| Extreme Pressure (`<940` or `>1060 hPa`) | `0` | ✅ Clean |

## 3. Descriptive Statistics & IQR Outliers

| Feature | Min | 25% | Median | Mean | 75% | Max | Std | IQR Outliers |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Max_Temperature` | -13.6 | 12.9 | 20.3 | 20.5 | 28.4 | 46.2 | 10.01 | 6 (0.01%) |
| `Min_Temperature` | -26.3 | 3.7 | 10.0 | 9.96 | 16.6 | 32.9 | 8.5 | 71 (0.15%) |
| `WindSpeed` | 0.27 | 1.58 | 2.09 | 2.36 | 2.84 | 11.53 | 1.13 | 2063 (4.48%) |
| `CloudCover` | 0.0 | 8.0 | 33.0 | 39.38 | 68.0 | 100.0 | 33.17 | 0 (0.0%) |
| `Humidity` | 8.0 | 48.0 | 64.0 | 61.4 | 76.0 | 99.0 | 18.82 | 0 (0.0%) |
| `Pressure` | 990.9 | 1010.3 | 1014.7 | 1015.09 | 1019.6 | 1040.5 | 6.65 | 172 (0.37%) |
| `Uvi` | 0.2 | 3.32 | 5.44 | 5.48 | 7.74 | 10.2 | 2.51 | 0 (0.0%) |
| `Precipitation` | 0.0 | 0.0 | 0.0 | 1.74 | 0.8 | 92.9 | 4.94 | 8295 (18.02%) |

> **Note on IQR Outliers:** Values outside the IQR fences are flagged for review and retained in the dataset.

## 4. Regional Climate Breakdown (7 Regions of Turkey)

| City | Region | Days | Rainy Days (%) | Avg Max Temp (°C) | Avg Humidity (%) | Avg Cloud (%) | Annual Precip (mm) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Trabzon | Black Sea | 2,192 | **53.5%** | 18.9 | 76.2 | 62.3 | 1,045 |
| Bolu | Black Sea | 2,192 | **47.6%** | 17.4 | 72.0 | 53.5 | 888 |
| Samsun | Black Sea | 2,192 | **47.3%** | 19.0 | 74.1 | 52.7 | 875 |
| Erzurum | Eastern Anatolia | 2,192 | **41.2%** | 13.6 | 61.6 | 42.1 | 656 |
| İstanbul | Marmara | 2,192 | **38.7%** | 19.4 | 75.0 | 48.2 | 744 |
| Bursa | Marmara | 2,192 | **38.1%** | 20.3 | 69.2 | 44.2 | 933 |
| Edirne | Marmara | 2,192 | **32.3%** | 21.2 | 67.6 | 46.4 | 593 |
| Ankara | Central Anatolia | 2,192 | **30.3%** | 19.0 | 59.4 | 40.5 | 406 |
| Kayseri | Central Anatolia | 2,192 | **30.1%** | 19.1 | 56.2 | 38.3 | 472 |
| Isparta | Mediterranean | 2,192 | **30.1%** | 19.4 | 61.6 | 35.4 | 544 |
| Adana | Mediterranean | 2,192 | **29.7%** | 26.3 | 62.9 | 33.4 | 727 |
| Afyonkarahisar | Aegean | 2,192 | **29.5%** | 19.0 | 61.6 | 40.0 | 437 |
| Muğla | Aegean | 2,192 | **29.0%** | 21.3 | 58.7 | 31.4 | 1,056 |
| Van | Eastern Anatolia | 2,192 | **28.8%** | 15.6 | 60.5 | 35.9 | 376 |
| Konya | Central Anatolia | 2,192 | **25.0%** | 19.7 | 54.0 | 35.6 | 319 |
| Antalya | Mediterranean | 2,192 | **24.9%** | 25.3 | 58.5 | 29.5 | 819 |
| Gaziantep | Southeastern Anatolia | 2,192 | **24.2%** | 22.4 | 52.6 | 31.1 | 437 |
| İzmir | Aegean | 2,192 | **23.7%** | 24.1 | 60.8 | 31.2 | 648 |
| Diyarbakır | Southeastern Anatolia | 2,192 | **23.3%** | 23.8 | 51.2 | 32.5 | 508 |
| Malatya | Eastern Anatolia | 2,192 | **22.4%** | 20.4 | 48.9 | 33.7 | 458 |
| Şanlıurfa | Southeastern Anatolia | 2,192 | **21.4%** | 25.0 | 47.0 | 29.1 | 413 |

## 5. Top Engineered Features Correlated with Rain

| Rank | Feature | Pearson Correlation (`r`) | Meteorological Interpretation |
| :---: | :--- | ---: | :--- |
| 1 | `Cloud_Humidity` | `+0.6417` | Combined moisture + cloud density (strongest positive predictor) |
| 2 | `CloudCover` | `+0.6042` | Direct daily mean cloud coverage |
| 3 | `Humidity` | `+0.5076` | Ambient moisture availability |
| 4 | `Temp_Diff` | `-0.5036` | Narrow diurnal temperature swing occurs on overcast rainy days |
| 5 | `Dew_Spread` | `-0.4536` | Smaller gap between temperature and dew point → air near saturation |
| 6 | `Clear_Sky_Index` | `-0.4224` | High UV relative to cloud cover strongly indicates dry weather |
| 7 | `Uvi` | `-0.3829` | Cloud attenuation suppresses surface UV index |
| 8 | `Storm_Index` | `+0.3816` | Cloud cover weighted by low-pressure depth below 1016 hPa |
| 9 | `Hum_Wind` | `+0.3218` | Moisture advection driven by wind |
| 10 | `Max_Temperature` | `-0.3115` | Cooler daytime highs accompany frontal rain systems |
| 11 | `Temp_Mean` | `-0.2423` | Derived atmospheric feature |
| 12 | `Month_Sin` | `+0.2059` | Derived atmospheric feature |

# RainCast AI

RainCast estimates the probability of rain from weather measurements. The PyQt6 desktop app accepts manual input, can fill in weather conditions from Open-Meteo and displays a live map of all **81 provincial capitals in Türkiye**. The training and evaluation data cover **21 cities**, three in each geographical region.

The model classified **87.03%** of 7,665 observations correctly on the 2025 holdout, with a **ROC AUC of 0.9381**. The evaluation uses measurements from the day being classified. A next-day forecast would need a separate test using only information available at forecast time.

## Run the desktop app

On Windows with Python 3.12, clone this repository or extract the ZIP into a new directory. Run [Baslat.cmd](Baslat.cmd). The first launch downloads dependencies into a local `.venv`. The [trained model](models/rain_model_21.pkl) is included.

Enter readings by hand to run the model offline. City lookup and the live map require an internet connection. You can also install and start the app from PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

## Geographic coverage

| Region | Original city | Additional cities |
| --- | --- | --- |
| Marmara | İstanbul | Bursa, Edirne |
| Central Anatolia | Ankara | Konya, Kayseri |
| Aegean | İzmir | Muğla, Afyonkarahisar |
| Mediterranean | Antalya | Adana, Isparta |
| Black Sea | Trabzon | Samsun, Bolu |
| Eastern Anatolia | Erzurum | Van, Malatya |
| Southeastern Anatolia | Diyarbakır | Şanlıurfa, Gaziantep |

[City selection](src/coverage21.py) covers coastal and inland locations. [Coordinates](src/weather_api.py) represent provincial capitals. Conditions elsewhere in each province may differ. We have no separate accuracy estimates for the other 60 cities on the map.

## Data and model

- Each city contributes 2,192 daily observations from 2020 through 2025. The [original archive](data/turkey_weather_dataset.csv) contains 15,344 records. The [expanded dataset](data/turkey_weather_21.csv) adds 30,688 records for a total of **46,032**, with no missing values or duplicate city and date pairs.
- A day counts as rainy when total precipitation exceeds 0.2 mm. The classifier uses [18 weather and calendar features](src/features.py). City and region labels are excluded from the inputs.
- [Training](src/train_model.py) combines five classifiers by weighted soft voting. HistGradientBoosting has weight 3. Gradient Boosting, Random Forest, Extra Trees and the multilayer perceptron each have weight 2.
- [Open-Meteo historical data](https://open-meteo.com/en/docs/historical-weather-api) are used under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We standardized column names and estimated historical UV from solar radiation. The live interface uses Open-Meteo's UV index directly.

[Data quality report](docs/EDA_REPORT.md) · [Evaluation results by city](docs/metrics_21.json)

![Rainfall rates and data quality across the training regions](docs/eda_overview.png)

## What changed when we added 14 cities?

We retrained both versions using the same method. Each of five validation folds held out one calendar year from 2020 through 2024. We selected the decision thresholds on those years alone and reserved 2025 for testing.

The expanded model improved accuracy on the 14 additional cities from 86.89% to 87.24%. Accuracy on the original seven cities fell slightly, from 86.73% to 86.61%. Both models used the same 7,665 test observations. F1 refers to the rainy class.

| 2025 test group | Records | Accuracy (7) | Accuracy (21) | ROC AUC (7) | ROC AUC (21) | F1 (7) | F1 (21) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All 21 cities | 7,665 | 86.84% | 87.03% | 0.9351 | 0.9381 | 0.7477 | 0.7535 |
| Original 7 cities | 2,555 | 86.73% | 86.61% | 0.9388 | 0.9375 | 0.7711 | 0.7711 |
| Additional 14 cities | 5,110 | 86.89% | 87.24% | 0.9333 | 0.9386 | 0.7339 | 0.7431 |
| İstanbul | 365 | 81.10% | 80.82% | 0.8990 | 0.9000 | 0.7336 | 0.7445 |
| Bursa | 365 | 85.75% | 86.03% | 0.9162 | 0.9205 | 0.7547 | 0.7671 |
| Edirne | 365 | 81.37% | 84.38% | 0.8814 | 0.9052 | 0.6937 | 0.7324 |
| Ankara | 365 | 83.56% | 83.56% | 0.9132 | 0.9210 | 0.6774 | 0.6774 |
| Konya | 365 | 87.40% | 88.77% | 0.9340 | 0.9363 | 0.6849 | 0.7211 |
| Kayseri | 365 | 87.12% | 87.12% | 0.9516 | 0.9513 | 0.7403 | 0.7374 |
| İzmir | 365 | 88.77% | 89.04% | 0.9434 | 0.9460 | 0.6917 | 0.7101 |
| Muğla | 365 | 90.96% | 92.33% | 0.9651 | 0.9687 | 0.7898 | 0.8272 |
| Afyonkarahisar | 365 | 84.66% | 84.66% | 0.9230 | 0.9288 | 0.6923 | 0.6782 |
| Antalya | 365 | 88.77% | 90.14% | 0.9440 | 0.9449 | 0.7389 | 0.7662 |
| Adana | 365 | 84.66% | 85.21% | 0.9016 | 0.9280 | 0.6744 | 0.6860 |
| Isparta | 365 | 88.49% | 88.49% | 0.9401 | 0.9434 | 0.7500 | 0.7439 |
| Trabzon | 365 | 87.67% | 87.12% | 0.9539 | 0.9525 | 0.8849 | 0.8828 |
| Samsun | 365 | 81.37% | 80.55% | 0.9028 | 0.9117 | 0.7914 | 0.7881 |
| Bolu | 365 | 85.75% | 84.66% | 0.9416 | 0.9388 | 0.8169 | 0.8069 |
| Erzurum | 365 | 86.30% | 84.11% | 0.9404 | 0.9334 | 0.7899 | 0.7411 |
| Van | 365 | 88.22% | 87.67% | 0.9111 | 0.9152 | 0.7394 | 0.7273 |
| Malatya | 365 | 88.77% | 89.32% | 0.9504 | 0.9588 | 0.6306 | 0.6549 |
| Diyarbakır | 365 | 90.96% | 91.51% | 0.9530 | 0.9597 | 0.7179 | 0.7350 |
| Şanlıurfa | 365 | 90.96% | 91.23% | 0.9677 | 0.9670 | 0.6207 | 0.6522 |
| Gaziantep | 365 | 90.96% | 90.96% | 0.9735 | 0.9741 | 0.6857 | 0.7080 |

The 21-city model reached **85.95%** accuracy in cross-validation at a decision threshold of **0.515**. After evaluation, we refitted the desktop model on all six years of observations.

## Test and reproduce

Run these commands from the project root after installation. The last command retrains the model and replaces the local model and metrics files.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.eda
.\.venv\Scripts\python.exe -m src.train_model --jobs 3
```

To rebuild the archive first, run `.\.venv\Scripts\python.exe -m src.fetch_dataset`. It keeps the original seven series, downloads the other 14 and validates the combined CSV. Temporary files go to `data/.archive21`. Rerun analysis and training after refreshing the archive. For optional experiment tracking, install `mlflow` and append `--mlflow` to the training command.

## Earlier release

The [seven-city technical report](docs/technical_report_7.md), [original Turkish PDF](docs/RainCast_AI_Teknik_Rapor.pdf), [earlier dashboard](docs/dashboard.png) and `models/rain_model.pkl` describe the previous release. The comparison above uses a common evaluation protocol for both versions.

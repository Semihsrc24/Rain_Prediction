# RainCast AI technical report · Seven-city release

This report documents the historical model in `models/rain_model.pkl`. For the current 21-city model, see the [project overview](../README.md) and [evaluation data](metrics_21.json). The two releases use different validation procedures.

## System design

The Python 3.12 application uses PyQt6 for the desktop interface and Qt WebEngine with Leaflet for the map. Open-Meteo supplies historical observations and live weather. Background workers handle requests so the user can continue interacting with the window. The client discards stale responses when the selected city changes.

pandas and NumPy prepare the training data. scikit-learn trains the ensemble and joblib saves the model. MLflow tracking is optional. The email dialog uses local SMTP settings. Keep those settings in a local `.env` file.

## From one city to seven

The earlier 1,536-day series contained six maximum cloud cover readings of 101% and four minimum readings of −1%. Surface pressure also varied with elevation, making it difficult to apply a model trained in İstanbul to higher cities such as Ankara and Erzurum.

The replacement dataset uses mean sea level pressure and covers one city per geographical region. The [seven-city archive](../data/turkey_weather_dataset.csv) contains 15,344 city-days from 2020 through 2025. The release checks found no missing values or duplicate city-days.

## Inputs and classification

The classifier labels days with more than 0.2 mm of precipitation as rainy. Seven measurements and the calendar month supply 18 features. Derived inputs include mean temperature, daily range, dew point and dew point spread, cloud cover times humidity, UV relative to cloud cover, pressure deviation, a storm index, wind times humidity and sine and cosine encodings of month.

| Indicator | Calculation | Reported association with rain |
| --- | --- | ---: |
| Cloud and humidity | Cloud cover × humidity / 100 | +0.6425 |
| Temperature range | Daily maximum minus minimum | −0.4934 |
| Dew point spread | Mean temperature minus dew point | −0.4459 |
| Clear sky index | UV / (cloud cover + 5) | −0.4256 |
| Storm index | Cloud cover × max(0, 1016 − pressure) / 100 | +0.3733 |
| Pressure deviation | Pressure − 1013.25 | −0.14 |
| Humidity and wind | Humidity × wind speed / 100 | +0.2589 |

The five classifiers contribute probabilities. Histogram gradient boosting has weight 3 and L2 regularization of 1.5. Each remaining classifier has weight 2. Gradient boosting uses 80% subsampling, the random forest uses 200 trees, Extra Trees randomizes split thresholds and the MLP uses standardized inputs, hidden layers of 96 and 48 units and early stopping.

## Evaluation

| Protocol | Predictions | Accuracy | ROC AUC |
| --- | ---: | ---: | ---: |
| Stratified five-fold cross-validation | 15,344 | 85.83% | 0.9322 |
| Train on 2020–2024 and test on 2025 | 2,555 | 86.58% | 0.9386 |

Out-of-fold precision for rain was approximately 82%, recall 75%, F1 0.7802 and Brier score 0.0987. The chronological split measures performance on a later year. Neither protocol measures a real-time next-day forecast.

## Interface and testing

![Original prediction panel](dashboard.png)

![Map of the 81 provincial capitals](turkey_map.png)

The historical release passed 23 tests covering feature order and bounds, dataset integrity, model behavior, mocked weather requests and the PyQt6 interface. UI checks included presets, inverted temperatures, stale requests, offline errors, map controls and the email dialog.

[Original report in Turkish](RainCast_AI_Teknik_Rapor.pdf)

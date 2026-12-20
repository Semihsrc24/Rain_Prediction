"""Build the separate 21-city archive, reusing the original seven historical series."""
import time

import numpy as np
import pandas as pd
import requests

from .coverage21 import START, END, CITY_REGION, ORIGINAL, ADDED, BASE, DATA
from .weather_api import TURKEY_CITIES

ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

DAILY_FIELDS = ",".join(
    [
        "temperature_2m_max",
        "temperature_2m_min",
        "wind_speed_10m_mean",
        "cloud_cover_mean",
        "relative_humidity_2m_mean",
        "pressure_msl_mean",
        "shortwave_radiation_sum",
        "precipitation_sum",
    ]
)



def validate(frame, cities):
    expected = pd.date_range(START, END).strftime('%Y-%m-%d')
    if set(frame.city) != set(cities) or frame.isna().any().any():
        raise ValueError('Incomplete cities or missing measurements')
    for name, rows in frame.groupby('city'):
        if sorted(rows.date) != list(expected) or not (rows.region == CITY_REGION[name]).all():
            raise ValueError(f'{name}: incomplete dates, duplicates or wrong region')
    vals = frame.drop(columns=['date', 'city', 'region']).to_numpy(dtype=float)
    if not np.isfinite(vals).all() or not (frame.Max_Temperature >= frame.Min_Temperature).all():
        raise ValueError('Invalid numbers or inverted temperature')
    for col in ['CloudCover','Humidity']:
        if not frame[col].between(0,100).all():
            raise ValueError(col)
    if (frame[['Precipitation','WindSpeed']] < 0).any().any():
        raise ValueError('Negative precipitation or wind speed')


def retrieve(city):
    region = CITY_REGION[city]
    lat, lon = TURKEY_CITIES[city]
    params = {'latitude':lat,'longitude':lon,'start_date':START,'end_date':END,
              'timezone':'Europe/Istanbul','wind_speed_unit':'ms','daily':DAILY_FIELDS}
    for attempt in range(4):
        try:
            response = requests.get(ARCHIVE_URL, params=params, timeout=(10, 90))
            if response.status_code == 429 and attempt < 3:
                retry = response.headers.get('Retry-After', '')
                wait = max(65, int(retry) if retry.isdigit() else 65)
                print(f'API quota: waiting {wait} seconds', flush=True)
                time.sleep(wait)
                continue
            response.raise_for_status()
            entry = response.json()
            break
        except (requests.Timeout, requests.HTTPError) as exc:
            if attempt == 3 or (isinstance(exc, requests.HTTPError) and response.status_code < 500):
                raise
            time.sleep(20 * (attempt+1))
    if abs(entry['latitude']-lat)>.4 or abs(entry['longitude']-lon)>.4:
        raise ValueError(f'Unexpected coordinates returned for {city}')
    daily = entry["daily"]
    sw_rad = pd.to_numeric(pd.Series(daily["shortwave_radiation_sum"]), errors="coerce")
    # Preserve the seven-city archive's radiation proxy for consistent input features.
    uv_est = np.clip((sw_rad / 3.15).round(2), 0.2, 11.5)

    city_df = pd.DataFrame(
        {
            "date": daily["time"],
            "city": city,
            "region": region,
            "Max_Temperature": daily["temperature_2m_max"],
            "Min_Temperature": daily["temperature_2m_min"],
            "WindSpeed": daily["wind_speed_10m_mean"],
            "CloudCover": np.clip(pd.to_numeric(daily["cloud_cover_mean"], errors="coerce"), 0, 100),
            "Humidity": np.clip(
                pd.to_numeric(daily["relative_humidity_2m_mean"], errors="coerce"), 1, 100
            ),
            "Pressure": daily["pressure_msl_mean"],
            "Shortwave_Radiation": sw_rad,
            "Uvi": uv_est,
            "Precipitation": daily["precipitation_sum"],
        }
    )

    validate(city_df, [city])
    return city_df


def write_csv(frame, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    frame.to_csv(tmp, index=False, lineterminator='\n')
    tmp.replace(path)


def build():
    baseline = pd.read_csv(BASE)
    validate(baseline, ORIGINAL)
    frames=[baseline]
    cache = DATA.parent / '.archive21'
    last_request = -1e6
    for city in ADDED:
        path = cache / (city+'.csv')
        if path.is_file():
            block = pd.read_csv(path)
            validate(block,[city])
        else:
            time.sleep(max(0, 21 - (time.monotonic() - last_request)))
            last_request = time.monotonic()
            print('Open-Meteo:',city,flush=True)
            block = retrieve(city)
            write_csv(block,path)
        print(f'{city}: {len(block)}', flush=True)
        frames.append(block)
    result = pd.concat(frames, ignore_index=True)
    validate(result, CITY_REGION)
    write_csv(result, DATA)
    print(f'{len(result)} rows written to {DATA}',flush=True)


if __name__ == '__main__':
    build()

# model.py
import pandas as pd
import numpy as np
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings
warnings.filterwarnings('ignore')

def load_data(filepath):
    df = pd.read_csv(filepath)
    df = df.drop(columns=['.geo', 'system:index'], errors='ignore')
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date').reset_index(drop=True)
    df = df[df['TSS_count'] >= 10000].reset_index(drop=True)
    df = df[df['TSS_mean'] <= 1000].reset_index(drop=True)
    df = df[df['TSS_mean'] >= 10].reset_index(drop=True)
    return df

def get_status(tss_value):
    """
    Indeks Pencemar TSS - PP No. 22 Tahun 2021 Kelas II
    Baku mutu TSS = 50 mg/L
    Kategori: Permen LHK No. 27 Tahun 2021
    """
    baku_mutu_tss = 50
    ip = tss_value / baku_mutu_tss

    if ip <= 1.0:
        return f'Memenuhi Baku Mutu (IP: {ip:.2f})', '#1a9850'
    elif ip <= 5.0:
        return f'Cemar Ringan (IP: {ip:.2f})', '#4472C4'
    elif ip <= 10.0:
        return f'Cemar Sedang (IP: {ip:.2f})', '#FFFF00'
    else:
        return f'Cemar Berat (IP: {ip:.2f})', '#FF0000'

def predict_tss(df, n_steps=7):
    series = df['TSS_mean'].values
    model = ExponentialSmoothing(
        series,
        trend='add',
        seasonal=None,
        initialization_method='estimated'
    )
    fitted = model.fit(optimized=True)
    forecast = fitted.forecast(n_steps)
    last_date = df['date'].max()
    future_dates = pd.date_range(
        start=last_date + pd.Timedelta(days=1),
        periods=n_steps,
        freq='D'
    )
    df_forecast = pd.DataFrame({
        'date': future_dates,
        'TSS_predicted': forecast,
        'type': 'prediksi'
    })
    df_forecast['TSS_predicted'] = df_forecast['TSS_predicted'].clip(lower=10)
    return df_forecast

def get_latest_status(df):
    latest = df.iloc[-1]
    status, color = get_status(latest['TSS_mean'])
    return {
        'date': latest['date'].strftime('%d %B %Y'),
        'tss': round(latest['TSS_mean'], 2),
        'status': status,
        'color': color
    }

if __name__ == '__main__':
    df = load_data('data/TSS_Mahakam_clean.csv')
    print(f"Total data: {len(df)} baris")
    print(f"Rentang: {df['date'].min().date()} s/d {df['date'].max().date()}")
    forecast = predict_tss(df, n_steps=7)
    print(f"\nPrediksi 7 hari ke depan:")
    print(forecast[['date', 'TSS_predicted']].to_string())
    status = get_latest_status(df)
    print(f"\nStatus terbaru:")
    print(f"Tanggal : {status['date']}")
    print(f"TSS     : {status['tss']} mg/L")
    print(f"Status  : {status['status']}")
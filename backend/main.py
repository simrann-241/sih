from fastapi import FastAPI
import pandas as pd, os, re, glob, xarray as xr
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
DATA_PARQUET = os.path.join(DATA_DIR, 'profiles.parquet')

def build_parquet():
    profiles = []
    for fn in glob.glob(os.path.join(DATA_DIR, 'profile_*.nc')):
        ds = xr.open_dataset(fn)
        attrs = ds.attrs
        profiles.append({
            'float_id': attrs.get('PLATFORM_NUMBER', os.path.basename(fn)),
            'time': pd.to_datetime(attrs.get('JULD', '2023-03-10')),
            'lat': float(attrs.get('LATITUDE', 0.0)),
            'lon': float(attrs.get('LONGITUDE', 0.0)),
            'depth': ds['PRES'].values.tolist() if 'PRES' in ds else [],
            'temp': ds['TEMP'].values.tolist() if 'TEMP' in ds else [],
            'sal': ds['PSAL'].values.tolist() if 'PSAL' in ds else [],
        })
    if profiles:
        df = pd.DataFrame(profiles)
        df.to_parquet(DATA_PARQUET, index=False)
        return df
    return pd.DataFrame([])

# Load data at startup
if os.path.exists(DATA_PARQUET):
    df = pd.read_parquet(DATA_PARQUET)
    if df.empty:
        df = build_parquet()
else:
    df = build_parquet()

def parse_query(text: str):
    text = text.lower()
    params = {'var': None, 'lat_range': None, 'month': None, 'year': None}
    if 'salin' in text or 'psal' in text:
        params['var'] = 'sal'
    if 'temp' in text or 'temperature' in text:
        params['var'] = 'temp'
    if 'equator' in text:
        params['lat_range'] = (-2.0, 2.0)
    if "march 2023" in text or "mar 2023" in text:
        params['month'] = 3
        params['year'] = 2023
    return params

@app.post('/chat')
async def chat(payload: dict):
    query_text = payload.get('query', '') if isinstance(payload, dict) else ''
    params = parse_query(query_text)
    res = []
    if not df.empty:
        d = df.copy()
        if params['lat_range']:
            latmin, latmax = params['lat_range']
            d = d[(d['lat'] >= latmin) & (d['lat'] <= latmax)]
        if params['month'] and params['year']:
            d['time'] = pd.to_datetime(d['time'])
            d = d[(d['time'].dt.month == params['month']) & (d['time'].dt.year == params['year'])]
        for _, row in d.iterrows():
            res.append({
                'float_id': row['float_id'],
                'time': str(row['time']),
                'lat': row['lat'], 'lon': row['lon'],
                'depth': row['depth'], 'temp': row['temp'], 'sal': row['sal']
            })
    return {'query': query_text, 'params': params, 'count': len(res), 'profiles': res}

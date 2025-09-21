
import xarray as xr
import pandas as pd
import os, glob

DATA_DIR = os.path.join(os.path.dirname(__file__), '..', 'data')
OUT_PARQUET = os.path.join(os.path.dirname(__file__), '..', 'data', 'profiles.parquet')

profiles = []
for fn in glob.glob(os.path.join(DATA_DIR, 'profile_*.nc')):
    ds = xr.open_dataset(fn)
    attrs = ds.attrs
    float_id = attrs.get('PLATFORM_NUMBER', os.path.basename(fn))
    time = attrs.get('JULD', '2023-03-10T00:00:00Z')
    try:
        time = pd.to_datetime(time)
    except:
        time = pd.to_datetime('2023-03-10')
    lat = attrs.get('LATITUDE', 0.0)
    lon = attrs.get('LONGITUDE', 0.0)
    depth = ds['PRES'].values.tolist() if 'PRES' in ds else []
    temp = ds['TEMP'].values.tolist() if 'TEMP' in ds else []
    sal = ds['PSAL'].values.tolist() if 'PSAL' in ds else []
    profiles.append({
        'float_id': str(float_id),
        'time': time,
        'lat': float(lat),
        'lon': float(lon),
        'depth': depth,
        'temp': temp,
        'sal': sal
    })

if profiles:
    df = pd.DataFrame(profiles)
    df.to_parquet(OUT_PARQUET, index=False)
    print('Wrote', OUT_PARQUET)
else:
    print('No profiles found to ingest')

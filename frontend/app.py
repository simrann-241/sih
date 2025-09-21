
import streamlit as st
import requests, io, pandas as pd, plotly.express as px

st.set_page_config(page_title='FloatChat — ARGO Explorer', layout='wide')

st.markdown("""
# 🌊 FloatChat — ARGO Explorer
Try: _Show me salinity profiles near the equator in March 2023_
""")

query = st.text_input("Your query", value="Show me salinity profiles near the equator in March 2023")
if st.button("Run Query"):
    try:
        resp = requests.post("http://localhost:8000/chat", json={'query': query}, timeout=10)
        data = resp.json()
    except Exception as e:
        st.error(f"Backend request failed: {e}")
        data = None

    if data:
        st.markdown(f"**Query:** {data.get('query')}")
        st.markdown(f"**Matched profiles:** {data.get('count')}")
        profiles = data.get('profiles', [])
        if profiles:
            for p in profiles:
                st.markdown(f"**{p['float_id']}** — {p['time']} — lat={p['lat']:.3f}, lon={p['lon']:.3f}")
            # Map
            map_df = pd.DataFrame([{'lat': p['lat'], 'lon': p['lon'], 'float_id': p['float_id']} for p in profiles])
            fig_map = px.scatter_geo(map_df, lat='lat', lon='lon', hover_name='float_id', projection='natural earth')
            fig_map.update_layout(height=350, margin={'r':0,'t':0,'l':0,'b':0})
            st.plotly_chart(fig_map, use_container_width=True)
            # Profiles
            for var in ['sal', 'temp']:
                fig = None
                for p in profiles:
                    arr = p.get(var, [])
                    depth = p.get('depth', [])
                    if arr and depth:
                        dfp = pd.DataFrame({'depth': depth, var: arr}).sort_values('depth')
                        if fig is None:
                            fig = px.line(dfp, x=var, y='depth', title=f"{var.capitalize()} profiles")
                        else:
                            fig.add_scatter(x=dfp[var], y=dfp['depth'], mode='lines+markers', name=p['float_id'])
                if fig:
                    fig.update_yaxes(autorange='reversed', title_text='Depth (m)')
                    st.plotly_chart(fig, use_container_width=True)
            # Export
            export_rows = []
            for p in profiles:
                depth = p.get('depth', [])
                for i,d in enumerate(depth):
                    export_rows.append({
                        'float_id': p['float_id'],
                        'time': p['time'],
                        'lat': p['lat'],
                        'lon': p['lon'],
                        'depth': d,
                        'temp': p.get('temp', [None]*len(depth))[i] if p.get('temp') else None,
                        'sal': p.get('sal', [None]*len(depth))[i] if p.get('sal') else None
                    })
            df_export = pd.DataFrame(export_rows)
            csv_buffer = io.StringIO()
            df_export.to_csv(csv_buffer, index=False)
            st.download_button('Export CSV', data=csv_buffer.getvalue(), file_name='floatchat_export.csv', mime='text/csv')
        else:
            st.info('No profiles matched your query.')
with st.expander('Raw backend response'):
    try:
        r = requests.post("http://localhost:8000/chat", json={'query': query}, timeout=10)
        st.json(r.json())
    except Exception as e:
        st.write('Backend not responding:', e)

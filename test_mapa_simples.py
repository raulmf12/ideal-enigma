import streamlit as st
import plotly.express as px
import json

st.title("Teste Simples do Mapa")

# Carregar GeoJSON
try:
    with open('mg_geojson.json', 'r', encoding='utf-8') as f:
        geojson_data = json.load(f)
    st.success(f"✅ GeoJSON carregado: {len(geojson_data['features'])} features")
except FileNotFoundError:
    st.error("❌ Arquivo GeoJSON não encontrado")
    st.stop()

# Criar mapa simples
st.write("Criando mapa...")
fig = px.choropleth(
    geojson=geojson_data,
    locations=[],
    title="Teste - Mapa de Minas Gerais"
)

fig.update_geos(
    fitbounds="geojson",
    visible=False
)

fig.update_layout(
    title_x=0.5,
    height=600,
    margin={"r":0,"t":50,"l":0,"b":0}
)

st.write("Exibindo mapa...")
st.plotly_chart(fig, use_container_width=True)
st.success("✅ Mapa exibido com sucesso!")
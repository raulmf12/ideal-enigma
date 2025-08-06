import json
import plotly.express as px
import streamlit as st

# Teste simples para verificar o carregamento do GeoJSON
print("Testando carregamento do GeoJSON...")

try:
    with open('mg_geojson.json', 'r', encoding='utf-8') as f:
        geojson_data = json.load(f)
    print(f"✅ GeoJSON carregado com sucesso! {len(geojson_data['features'])} features encontradas")
    
    # Teste de criação do mapa base
    print("Testando criação do mapa base...")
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
    
    print("✅ Mapa criado com sucesso!")
    print("Tipo do objeto fig:", type(fig))
    
except FileNotFoundError:
    print("❌ Arquivo mg_geojson.json não encontrado")
except Exception as e:
    print(f"❌ Erro: {e}")
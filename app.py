import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from bigquery_client import BigQueryClient
import os
import json

# Configuração da página
st.set_page_config(
    page_title="Vanguardia Inteligência Eleitoral",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Título principal
st.title("🗳️ Vanguardia Inteligência Eleitoral - MG 2022")
st.markdown("### 🏛️ Deputados Federais - Minas Gerais 2022")
st.markdown("---")

# Verificar se as variáveis de ambiente estão configuradas
required_vars = [os.getenv('GOOGLE_CLOUD_PROJECT_ID'), 
                os.getenv('BIGQUERY_DATASET'), 
                os.getenv('BIGQUERY_TABLE')]

if not all(required_vars):
    st.error("⚠️ Configure as variáveis de ambiente no arquivo .env")
    st.info("""
    Crie um arquivo .env baseado no .env.example com as configurações necessárias.
    """)
    st.stop()

# Inicializar cliente BigQuery
@st.cache_resource
def init_bigquery_client():
    return BigQueryClient()

try:
    bq_client = init_bigquery_client()
    
    # Testar conexão
    if not bq_client.test_connection():
        st.error("❌ Erro na conexão com a base de dados. Verifique suas credenciais.")
        st.stop()
    
    st.success("✅ Conectado à base de dados com sucesso!")
    
except Exception as e:
    st.error(f"❌ Erro ao conectar com a base de dados: {e}")
    st.stop()

# Sidebar para navegação
st.sidebar.title("📊 Navegação")
page = st.sidebar.selectbox(
    "Escolha uma análise:",
    ["📈 Visão Geral", "🏆 Candidatos Mais Votados", "🏛️ Análise por Partido", 
     "🏘️ Análise por Município", "🗺️ Mapa de Análise"]
)

# Cache para dados
@st.cache_data(ttl=3600)  # Cache por 1 hora
def load_estatisticas_gerais():
    return bq_client.get_estatisticas_gerais()

@st.cache_data(ttl=3600)
def load_candidatos_mais_votados(limite=20):
    return bq_client.get_candidatos_mais_votados(limite)

@st.cache_data(ttl=3600)
def load_votos_por_partido():
    return bq_client.get_votos_por_partido()

@st.cache_data(ttl=3600)
def load_municipios_mg():
    return bq_client.get_municipios_mg()

if page == "📈 Visão Geral":
    st.header("📈 Visão Geral dos Dados")
    
    # Carregar estatísticas gerais
    stats = load_estatisticas_gerais()
    
    # Métricas principais
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total de Candidatos", f"{stats['total_candidatos'] or 0:,}")
    
    with col2:
        st.metric("Total de Municípios", f"{stats['total_municipios'] or 0:,}")
    
    with col3:
        st.metric("Total de Partidos", f"{stats['total_partidos'] or 0:,}")
    
    with col4:
        st.metric("Total de Votos", f"{stats['total_votos'] or 0:,}")
    
    st.markdown("---")
    
    # Gráficos de visão geral
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🏛️ Votos por Partido (Top 10)")
        df_partidos = load_votos_por_partido().head(10)
        fig_partidos = px.bar(
            df_partidos, 
            x='sigla_partido', 
            y='total_votos',
            title="Distribuição de Votos por Partido",
            labels={'total_votos': 'Total de Votos', 'sigla_partido': 'Partido'}
        )
        st.plotly_chart(fig_partidos, use_container_width=True)
    
    with col2:
        st.subheader("👥 Candidatos por Partido (Top 10)")
        fig_candidatos = px.bar(
            df_partidos, 
            x='sigla_partido', 
            y='total_candidatos',
            title="Número de Candidatos por Partido",
            labels={'total_candidatos': 'Total de Candidatos', 'sigla_partido': 'Partido'}
        )
        st.plotly_chart(fig_candidatos, use_container_width=True)

elif page == "🏆 Candidatos Mais Votados":
    st.header("🏆 Candidatos Mais Votados")
    
    # Controles
    col1, col2 = st.columns([1, 3])
    
    with col1:
        limite = st.slider("Número de candidatos:", 5, 50, 20)
    
    # Carregar dados
    df_candidatos = load_candidatos_mais_votados(limite)
    
    # Tabela
    st.subheader(f"Top {limite} Candidatos")
    
    # Formatação da tabela
    df_display = df_candidatos.copy()
    df_display['total_votos'] = df_display['total_votos'].apply(lambda x: f"{x:,}")
    
    # Usar nome do candidato se disponível, senão usar título eleitoral
    if 'nome_candidato' in df_display.columns:
        df_display = df_display[['numero_candidato', 'nome_candidato', 'sigla_partido', 'total_votos']]
        df_display.columns = ['Número', 'Candidato', 'Partido', 'Total de Votos']
    else:
        df_display = df_display[['numero_candidato', 'titulo_eleitoral_candidato', 'sigla_partido', 'total_votos']]
        df_display.columns = ['Número', 'Candidato', 'Partido', 'Total de Votos']
    
    st.dataframe(df_display, use_container_width=True)
    
    # Gráfico
    st.subheader("📊 Visualização")
    
    # Usar nome do candidato se disponível, senão usar título eleitoral
    df_grafico = df_candidatos.head(15).copy()
    if 'nome_candidato' in df_grafico.columns:
        x_field = 'nome_candidato'
        x_label = 'Candidato (CSV)'
    else:
        x_field = 'titulo_eleitoral_candidato'
        x_label = 'Candidato'
    
    fig = px.bar(
        df_grafico, 
        x=x_field, 
        y='total_votos',
        color='sigla_partido',
        title=f"Top 15 Candidatos Mais Votados",
        labels={'total_votos': 'Total de Votos', x_field: x_label}
    )
    fig.update_xaxes(tickangle=45)
    st.plotly_chart(fig, use_container_width=True)

elif page == "🏛️ Análise por Partido":
    st.header("🏛️ Análise por Partido")
    
    df_partidos = load_votos_por_partido()
    
    # Métricas
    total_partidos = len(df_partidos)
    total_votos = df_partidos['total_votos'].sum()
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total de Partidos", total_partidos)
    with col2:
        st.metric("Total de Votos", f"{total_votos:,}")
    
    # Adicionar percentual
    df_partidos['percentual'] = (df_partidos['total_votos'] / total_votos * 100).round(2)
    
    # Tabela completa
    st.subheader("📋 Todos os Partidos")
    df_display = df_partidos.copy()
    df_display['total_votos'] = df_display['total_votos'].apply(lambda x: f"{x:,}")
    df_display['total_candidatos'] = df_display['total_candidatos'].apply(lambda x: f"{x:,}")
    df_display['percentual'] = df_display['percentual'].apply(lambda x: f"{x}%")
    df_display.columns = ['Partido', 'Total de Votos', 'Candidatos', 'Percentual']
    
    st.dataframe(df_display, use_container_width=True)
    
    # Gráfico de pizza
    st.subheader("🥧 Distribuição de Votos (Top 10)")
    top_10 = df_partidos.head(10)
    outros_votos = df_partidos.iloc[10:]['total_votos'].sum()
    
    if outros_votos > 0:
        outros_row = pd.DataFrame({
            'sigla_partido': ['OUTROS'],
            'total_votos': [outros_votos],
            'percentual': [outros_votos / total_votos * 100]
        })
        pie_data = pd.concat([top_10[['sigla_partido', 'total_votos']], outros_row[['sigla_partido', 'total_votos']]])
    else:
        pie_data = top_10[['sigla_partido', 'total_votos']]
    
    fig_pie = px.pie(
        pie_data, 
        values='total_votos', 
        names='sigla_partido',
        title="Distribuição de Votos por Partido"
    )
    st.plotly_chart(fig_pie, use_container_width=True)

elif page == "🏘️ Análise por Município":
    st.header("🏘️ Análise por Município")
    
    # Carregar municípios com nomes
    df_municipios = bq_client.get_resumo_municipios()
    
    st.subheader("🏙️ Selecionar Município")
    
    # Criar opções com nome e código para o selectbox
    municipio_opcoes = {}
    for _, row in df_municipios.iterrows():
        nome = row.get('nome_municipio', f"Município {row['id_municipio']}")
        codigo = row['id_municipio']
        municipio_opcoes[f"{nome} ({codigo})"] = codigo
    
    municipio_display = st.selectbox(
        "Escolha um município:",
        options=list(municipio_opcoes.keys()),
        index=0
    )
    
    municipio_selecionado = municipio_opcoes[municipio_display] if municipio_display else None
    
    if municipio_selecionado:
        # Carregar dados do município
        @st.cache_data(ttl=3600)
        def load_dados_municipio(id_municipio):
            return bq_client.get_votos_por_municipio(id_municipio)
        
        df_municipio = load_dados_municipio(municipio_selecionado)
        
        if not df_municipio.empty:
            # Métricas do município
            total_votos_municipio = df_municipio['total_votos'].sum()
            total_candidatos_municipio = len(df_municipio)
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total de Votos", f"{total_votos_municipio:,}")
            with col2:
                st.metric("Total de Candidatos", total_candidatos_municipio)
            
            # Top candidatos no município
            nome_municipio = municipio_display.split(' (')[0]  # Extrair nome do display
            
            # Opção para mostrar todos os candidatos
            mostrar_todos = st.checkbox("Mostrar todos os candidatos", key=f"todos_{municipio_selecionado}")
            
            if mostrar_todos:
                st.subheader(f"🏆 Todos os Candidatos em {nome_municipio}")
                top_candidatos = df_municipio
            else:
                st.subheader(f"🏆 Top 20 Candidatos em {nome_municipio}")
                top_candidatos = df_municipio.head(20)
            
            # Tabela
            df_display = top_candidatos.copy()
            df_display['total_votos'] = df_display['total_votos'].apply(lambda x: f"{x:,}")
            
            # Usar nome do candidato se disponível, senão usar título eleitoral
            if 'nome_candidato' in df_display.columns:
                df_display = df_display[['numero_candidato', 'nome_candidato', 'sigla_partido', 'total_votos']]
                df_display.columns = ['Número', 'Candidato', 'Partido', 'Votos']
            else:
                df_display = df_display[['numero_candidato', 'titulo_eleitoral_candidato', 'sigla_partido', 'total_votos']]
                df_display.columns = ['Número', 'Candidato', 'Partido', 'Votos']
            
            st.dataframe(df_display, use_container_width=True)
            
            # Gráfico (sempre mostra top 10 para legibilidade)
            df_grafico_municipio = df_municipio.head(10).copy()
            
            # Usar nome do candidato se disponível, senão usar título eleitoral
            if 'nome_candidato' in df_grafico_municipio.columns:
                x_field = 'nome_candidato'
                x_label = 'Candidato (CSV)'
            else:
                x_field = 'titulo_eleitoral_candidato'
                x_label = 'Candidato'
            
            fig = px.bar(
                df_grafico_municipio, 
                x=x_field, 
                y='total_votos',
                color='sigla_partido',
                title=f"Top 10 Candidatos em {nome_municipio}"
            )
            fig.update_xaxes(tickangle=45)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("Nenhum dado encontrado para este município.")



# ===== MAPA DE ANÁLISE =====
elif page == "🗺️ Mapa de Análise":
    st.header("🗺️ Mapa de Análise")
    st.markdown("Visualize a performance dos candidatos por município em Minas Gerais")
    
    # Cache para carregar todos os candidatos
    @st.cache_data(ttl=3600)
    def load_todos_candidatos():
        try:
            # Carregar candidatos do arquivo CSV
            csv_path = 'CANDIDATOS-MG-2025-08-06T05_28_31.805Z.csv'
            df_candidatos = pd.read_csv(csv_path, sep=';')
            
            # Criar lista de candidatos para o dropdown
            candidatos_lista = []
            for _, row in df_candidatos.iterrows():
                candidatos_lista.append({
                    'nome': row['Nome'],
                    'numero': str(row['Número']),
                    'display': f"{row['Nome']} (Nº {row['Número']})"
                })
            
            # Ordenar por nome
            candidatos_lista.sort(key=lambda x: x['nome'])
            return candidatos_lista
        except Exception as e:
            st.error(f"Erro ao carregar candidatos: {e}")
            return []
    
    # Carregar lista de candidatos
    candidatos_lista = load_todos_candidatos()
    
    if candidatos_lista:
        # Dropdown com busca de candidatos
        opcoes_display = ["Selecione um candidato..."] + [c['display'] for c in candidatos_lista]
        
        candidato_escolhido = st.selectbox(
            "🗳️ Selecione um candidato para visualizar sua performance:",
            opcoes_display,
            key="dropdown_candidato_mapa"
        )
        
        candidato_selecionado = None
        if candidato_escolhido != "Selecione um candidato...":
            # Encontrar o candidato selecionado
            for candidato in candidatos_lista:
                if candidato['display'] == candidato_escolhido:
                    candidato_selecionado = candidato
                    break
            
            if candidato_selecionado:
                st.success(f"📊 Analisando: **{candidato_selecionado['nome']}** (Nº {candidato_selecionado['numero']})")
    else:
        st.error("Não foi possível carregar a lista de candidatos.")
    
    # Carregar dados do GeoJSON
    try:
        with open('mg_geojson.json', 'r', encoding='utf-8') as f:
            geojson_data = json.load(f)
        
        # Criar mapa de Minas Gerais
        st.markdown("### 🗺️ Mapa Interativo de Minas Gerais")
        
        if candidato_selecionado:
            # Carregar dados de votação do candidato por município
            with st.spinner(f"Carregando dados de votação de {candidato_selecionado['nome']}..."):
                df_votos = bq_client.get_votos_candidato_por_municipio(candidato_selecionado['numero'])
            
            if not df_votos.empty:
                # Extrair todos os municípios do GeoJSON
                municipios_geojson = []
                for feature in geojson_data['features']:
                    municipios_geojson.append({
                        'codigo_ibge': feature['properties']['GEOCODIGO'],
                        'nome_municipio': feature['properties']['NOME']
                    })
                
                df_municipios = pd.DataFrame(municipios_geojson)
                
                # Fazer merge com os dados de votação
                df_mapa = df_municipios.merge(
                    df_votos[['codigo_ibge', 'total_votos']], 
                    on='codigo_ibge', 
                    how='left'
                )
                
                # Preencher valores nulos com 0
                df_mapa['total_votos'] = df_mapa['total_votos'].fillna(0)
                
                # Calcular percentual para normalização
                max_votos = df_mapa['total_votos'].max()
                df_mapa['percentual'] = (df_mapa['total_votos'] / max_votos * 100) if max_votos > 0 else 0
                
                # Criar mapa colorido baseado nos votos
                fig = px.choropleth(
                    df_mapa,
                    geojson=geojson_data,
                    locations='codigo_ibge',
                    color='total_votos',
                    hover_name='nome_municipio',
                    hover_data={
                        'codigo_ibge': True, 
                        'total_votos': ':,',
                        'percentual': ':.1f'
                    },
                    featureidkey="properties.GEOCODIGO",
                    color_continuous_scale='Blues',  # Escala de azul: mais claro = menos votos, mais escuro = mais votos
                    title=f"Performance de {candidato_selecionado['nome']} por Município",
                    labels={
                        'codigo_ibge': 'Código IBGE',
                        'total_votos': 'Total de Votos',
                        'percentual': 'Percentual (%)'
                    }
                )
                
                # Configurar layout do mapa
                fig.update_layout(
                    title_x=0.5,
                    height=600,
                    margin={"r":0,"t":50,"l":0,"b":0},
                    coloraxis_colorbar=dict(
                        title="Votos"
                    )
                )
                
                fig.update_geos(
                    fitbounds="geojson",
                    visible=False
                )
                
                # Mostrar o mapa
                st.plotly_chart(fig, use_container_width=True)
                
                # Estatísticas do candidato
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Total de Votos", f"{df_votos['total_votos'].sum():,}")
                
                with col2:
                    municipios_com_votos = len(df_votos[df_votos['total_votos'] > 0])
                    st.metric("Municípios com Votos", f"{municipios_com_votos}")
                
                with col3:
                    if not df_votos.empty:
                        melhor_municipio = df_votos.iloc[0]
                        st.metric("Melhor Performance", f"{melhor_municipio['nome_municipio']} ({melhor_municipio['total_votos']:,} votos)")
                
            else:
                st.warning(f"Nenhum dado de votação encontrado para {candidato_selecionado['nome']}.")
                # Mostrar mapa base
                municipios_data = []
                for feature in geojson_data['features']:
                    municipios_data.append({
                        'codigo_ibge': feature['properties']['GEOCODIGO'],
                        'nome_municipio': feature['properties']['NOME'],
                        'valor': 1
                    })
                
                df_base = pd.DataFrame(municipios_data)
                
                fig = px.choropleth(
                    df_base,
                    geojson=geojson_data,
                    locations='codigo_ibge',
                    color='valor',
                    hover_name='nome_municipio',
                    hover_data={'codigo_ibge': True, 'valor': False},
                    featureidkey="properties.GEOCODIGO",
                    color_continuous_scale=[[0, '#f0f0f0'], [1, '#f0f0f0']],
                    title="Mapa de Minas Gerais"
                )
                
                fig.update_layout(coloraxis_showscale=False)
                fig.update_geos(fitbounds="geojson", visible=False)
                fig.update_layout(title_x=0.5, height=600, margin={"r":0,"t":50,"l":0,"b":0})
                
                st.plotly_chart(fig, use_container_width=True)
        
        else:
            # Mostrar mapa base quando nenhum candidato está selecionado
            municipios_data = []
            for feature in geojson_data['features']:
                municipios_data.append({
                    'codigo_ibge': feature['properties']['GEOCODIGO'],
                    'nome_municipio': feature['properties']['NOME'],
                    'valor': 1
                })
            
            df_base = pd.DataFrame(municipios_data)
            
            fig = px.choropleth(
                df_base,
                geojson=geojson_data,
                locations='codigo_ibge',
                color='valor',
                hover_name='nome_municipio',
                hover_data={'codigo_ibge': True, 'valor': False},
                featureidkey="properties.GEOCODIGO",
                color_continuous_scale=[[0, '#f0f0f0'], [1, '#f0f0f0']],
                title="Mapa de Minas Gerais - Selecione um candidato para visualizar os dados"
            )
            
            fig.update_layout(coloraxis_showscale=False)
            fig.update_geos(fitbounds="geojson", visible=False)
            fig.update_layout(title_x=0.5, height=600, margin={"r":0,"t":50,"l":0,"b":0})
            
            st.plotly_chart(fig, use_container_width=True)
            
            st.info("👆 Selecione um candidato acima para visualizar sua distribuição de votos no mapa.")
        
    except FileNotFoundError:
        st.error("❌ Arquivo de dados geográficos não encontrado. Verifique se o arquivo mg_geojson.json está presente.")
    except Exception as e:
        st.error(f"❌ Erro ao carregar o mapa: {e}")
    
    # ===== ANÁLISE DETALHADA POR CANDIDATO =====
    if candidato_selecionado:
        st.markdown("---")
        st.header("👤 Análise Detalhada por Candidato")
        st.markdown(f"Dados específicos de **{candidato_selecionado['nome']}**")
        
        numero_candidato_analise = candidato_selecionado['numero']
        # Carregar dados do candidato para análise detalhada
        @st.cache_data(ttl=3600)
        def load_detalhes_candidato_analise(numero):
            return bq_client.get_detalhes_candidato(numero)
        
        df_candidato_analise = load_detalhes_candidato_analise(numero_candidato_analise)
        
        if not df_candidato_analise.empty:
            # Informações gerais
            candidato_info_analise = df_candidato_analise.iloc[0]
            total_votos_analise = df_candidato_analise['votos'].sum()
            total_municipios_analise = len(df_candidato_analise)
            
            st.subheader(f"📋 {candidato_info_analise['titulo_eleitoral_candidato']}")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Número", candidato_info_analise['numero_candidato'])
            with col2:
                st.metric("Partido", candidato_info_analise['sigla_partido'])
            with col3:
                st.metric("Total de Votos", f"{total_votos_analise:,}")
            with col4:
                st.metric("Municípios", total_municipios_analise)
            
            # Resultado
            if candidato_info_analise['resultado']:
                if candidato_info_analise['resultado'].upper() in ['ELEITO', 'SUPLENTE']:
                    st.success(f"🎉 Status: {candidato_info_analise['resultado']}")
                else:
                    st.info(f"📊 Status: {candidato_info_analise['resultado']}")
            
            # Tabela de votos por município
            st.subheader("🗳️ Votos por Município")
            
            df_display_analise = df_candidato_analise.copy()
            df_display_analise = df_display_analise.sort_values('votos', ascending=False)
            df_display_analise['votos'] = df_display_analise['votos'].apply(lambda x: f"{x:,}")
            
            # Usar nome do município se disponível, senão usar código
            if 'nome_municipio' in df_display_analise.columns:
                df_display_analise = df_display_analise[['nome_municipio', 'votos']]
                df_display_analise.columns = ['Município', 'Votos']
            else:
                df_display_analise = df_display_analise[['id_municipio', 'votos']]
                df_display_analise.columns = ['Município', 'Votos']
            
            st.dataframe(df_display_analise, use_container_width=True)
            
            # Gráfico dos top municípios
            st.subheader("📊 Top 15 Municípios")
            top_municipios_analise = df_candidato_analise.nlargest(15, 'votos')
            
            # Usar nome do município se disponível, senão usar código
            x_field_analise = 'nome_municipio' if 'nome_municipio' in top_municipios_analise.columns else 'id_municipio'
            
            fig_analise = px.bar(
                top_municipios_analise, 
                x=x_field_analise, 
                y='votos',
                title=f"Votos de {candidato_info_analise['titulo_eleitoral_candidato']} por Município"
            )
            fig_analise.update_xaxes(tickangle=45)
            st.plotly_chart(fig_analise, use_container_width=True)
            
        else:
             st.warning("Candidato não encontrado. Verifique o número digitado.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🗳️ Vanguardia Inteligência Eleitoral - Deputados Federais MG 2022</p>
        <p>Dados eleitorais oficiais do TSE</p>
    </div>
    """, 
    unsafe_allow_html=True
)
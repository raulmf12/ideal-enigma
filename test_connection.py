#!/usr/bin/env python3
"""
Script para testar a conexão com BigQuery e funcionalidades básicas
"""

import sys
import os
from bigquery_client import BigQueryClient
from dotenv import load_dotenv

def main():
    print("🔍 Testando conexão com BigQuery...")
    print("=" * 50)
    
    # Carregar variáveis de ambiente
    load_dotenv()
    
    # Verificar se as variáveis estão configuradas
    required_vars = ['GOOGLE_CLOUD_PROJECT_ID', 'BIGQUERY_DATASET', 'BIGQUERY_TABLE']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print("❌ Variáveis de ambiente não configuradas:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 Configure essas variáveis no arquivo .env")
        return False
    
    try:
        # Inicializar cliente
        print("🔧 Inicializando cliente BigQuery...")
        client = BigQueryClient()
        
        # Testar conexão
        print("🔗 Testando conexão...")
        if not client.test_connection():
            print("❌ Falha na conexão com BigQuery")
            return False
        
        print("✅ Conexão estabelecida com sucesso!")
        print(f"📊 Tabela: {client.get_table_reference()}")
        
        # Testar estatísticas gerais
        print("\n📈 Carregando estatísticas gerais...")
        stats = client.get_estatisticas_gerais()
        
        print("\n📋 Resumo dos dados:")
        print(f"   • Total de candidatos: {stats['total_candidatos']:,}")
        print(f"   • Total de municípios: {stats['total_municipios']:,}")
        print(f"   • Total de partidos: {stats['total_partidos']:,}")
        print(f"   • Total de votos: {stats['total_votos']:,}")
        
        # Testar top candidatos
        print("\n🏆 Top 5 candidatos mais votados:")
        top_candidatos = client.get_candidatos_mais_votados(5)
        
        for idx, row in top_candidatos.iterrows():
            print(f"   {idx+1}. {row['titulo_eleitoral_candidato']} ({row['sigla_partido']}) - {row['total_votos']:,} votos")
        
        # Testar top partidos
        print("\n🏛️ Top 5 partidos com mais votos:")
        top_partidos = client.get_votos_por_partido().head(5)
        
        for idx, row in top_partidos.iterrows():
            print(f"   {idx+1}. {row['sigla_partido']} - {row['total_votos']:,} votos ({row['total_candidatos']} candidatos)")
        
        # Testar municípios
        print("\n🏘️ Primeiros 5 municípios:")
        municipios = client.get_municipios_mg().head(5)
        
        for idx, row in municipios.iterrows():
            print(f"   • {row['id_municipio']} (TSE: {row['id_municipio_tse']})")
        
        print("\n✅ Todos os testes passaram com sucesso!")
        print("\n🚀 Para iniciar a aplicação web, execute:")
        print("   streamlit run app.py")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro durante os testes: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
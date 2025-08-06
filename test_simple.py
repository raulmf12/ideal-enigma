#!/usr/bin/env python3
"""
Teste simples de acesso ao BigQuery
"""

import os
from google.cloud import bigquery
from google.oauth2 import service_account
from dotenv import load_dotenv

def main():
    print("🔍 Teste simples de acesso ao BigQuery...")
    print("=" * 50)
    
    # Carregar variáveis de ambiente
    load_dotenv()
    
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
    dataset_id = os.getenv('BIGQUERY_DATASET')
    table_id = os.getenv('BIGQUERY_TABLE')
    credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    print(f"📊 Projeto: {project_id}")
    print(f"📊 Dataset: {dataset_id}")
    print(f"📊 Tabela: {table_id}")
    print(f"🔑 Credenciais: {credentials_path}")
    
    try:
        # Configurar credenciais
        if credentials_path and os.path.exists(credentials_path):
            credentials = service_account.Credentials.from_service_account_file(credentials_path)
            client = bigquery.Client(credentials=credentials, project=project_id)
            print("✅ Credenciais carregadas do arquivo")
        else:
            client = bigquery.Client(project=project_id)
            print("✅ Usando credenciais padrão")
        
        # Tentar acessar a tabela
        table_ref = f"{project_id}.{dataset_id}.{table_id}"
        print(f"\n🔍 Tentando acessar tabela: {table_ref}")
        
        # Usar uma query mais simples que não requer permissão de job creation
        try:
            table = client.get_table(table_ref)
            print(f"✅ Tabela encontrada!")
            print(f"   - Schema: {len(table.schema)} campos")
            print(f"   - Linhas: {table.num_rows:,}")
            print(f"   - Tamanho: {table.num_bytes:,} bytes")
            
            # Mostrar alguns campos do schema
            print("\n📋 Primeiros 10 campos da tabela:")
            for i, field in enumerate(table.schema[:10]):
                print(f"   {i+1}. {field.name} ({field.field_type})")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao acessar tabela: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Teste concluído com sucesso!")
        print("\n💡 Próximos passos:")
        print("   1. Instalar Streamlit: pip install streamlit plotly")
        print("   2. Executar aplicação: streamlit run app.py")
    else:
        print("\n❌ Teste falhou. Verifique as permissões no Google Cloud.")
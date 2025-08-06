#!/usr/bin/env python3
"""
Verificação básica do projeto BigQuery
"""

import os
from google.cloud import bigquery
from google.oauth2 import service_account
from dotenv import load_dotenv

def main():
    print("🔍 Verificação do Projeto BigQuery")
    print("=" * 50)
    
    # Carregar variáveis de ambiente
    load_dotenv()
    
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
    credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    print(f"📊 Projeto: {project_id}")
    print(f"🔑 Credenciais: {credentials_path}")
    
    # Verificar se arquivo de credenciais existe
    if credentials_path:
        if os.path.exists(credentials_path):
            print(f"✅ Arquivo de credenciais encontrado")
            try:
                with open(credentials_path, 'r') as f:
                    import json
                    creds_data = json.load(f)
                    print(f"   - Tipo: {creds_data.get('type', 'N/A')}")
                    print(f"   - Project ID: {creds_data.get('project_id', 'N/A')}")
                    print(f"   - Client Email: {creds_data.get('client_email', 'N/A')}")
            except Exception as e:
                print(f"   ❌ Erro ao ler credenciais: {e}")
        else:
            print(f"❌ Arquivo de credenciais não encontrado: {credentials_path}")
    
    print("\n" + "=" * 50)
    print("🧪 TESTE 1: Verificar acesso ao projeto")
    
    try:
        # Tentar com service account
        if credentials_path and os.path.exists(credentials_path):
            credentials = service_account.Credentials.from_service_account_file(credentials_path)
            client = bigquery.Client(credentials=credentials, project=project_id)
            print("✅ Cliente inicializado com service account")
        else:
            client = bigquery.Client(project=project_id)
            print("✅ Cliente inicializado com credenciais padrão")
        
        # Tentar uma operação muito básica
        try:
            # Apenas tentar listar datasets (sem iterar)
            datasets_iter = client.list_datasets()
            print("✅ Conseguimos criar um iterator de datasets")
            
            # Tentar converter para lista
            datasets = list(datasets_iter)
            print(f"✅ Conseguimos listar datasets: {len(datasets)} encontrados")
            
            if datasets:
                print("\n📋 Datasets encontrados:")
                for dataset in datasets:
                    print(f"   - {dataset.dataset_id}")
            else:
                print("\n⚠️  Nenhum dataset encontrado no projeto")
                print("\n💡 Isso pode significar:")
                print("   1. O projeto não tem datasets criados")
                print("   2. A service account não tem permissão para ver datasets")
                print("   3. Você está conectado ao projeto errado")
                
        except Exception as e:
            print(f"❌ Erro ao listar datasets: {e}")
            
            if "403" in str(e):
                print("\n🔧 Erro 403 - Problema de permissões")
                print("   Siga as instruções em: fix_permissions.md")
            elif "404" in str(e):
                print("\n🔧 Erro 404 - Projeto não encontrado")
                print(f"   Verifique se o projeto '{project_id}' existe")
            
    except Exception as e:
        print(f"❌ Erro ao inicializar cliente: {e}")
    
    print("\n" + "=" * 50)
    print("🧪 TESTE 2: Verificar se BigQuery está habilitado")
    
    try:
        # Tentar uma query muito simples
        query = "SELECT 1 as test"
        job_config = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False)
        
        query_job = client.query(query, job_config=job_config)
        print("✅ BigQuery API está habilitada e acessível")
        
    except Exception as e:
        print(f"❌ Erro ao testar BigQuery API: {e}")
        
        if "API has not been used" in str(e):
            print("\n🔧 BigQuery API não está habilitada")
            print("   Habilite em: https://console.cloud.google.com/apis/library/bigquery.googleapis.com")
    
    print("\n" + "=" * 50)
    print("📋 RESUMO E PRÓXIMOS PASSOS")
    print("\n1. 🔧 Resolver permissões:")
    print("   - Siga o guia: fix_permissions.md")
    print("   - Ou use: gcloud auth application-default login")
    
    print("\n2. 📊 Verificar dados:")
    print("   - Acesse: https://console.cloud.google.com/bigquery")
    print(f"   - Procure pelo dataset: {os.getenv('BIGQUERY_DATASET')}")
    print(f"   - Procure pela tabela: {os.getenv('BIGQUERY_TABLE')}")
    
    print("\n3. 🚀 Após resolver:")
    print("   - Execute: python test_connection.py")
    print("   - Instale: pip install streamlit plotly folium geopandas")
    print("   - Execute: streamlit run app.py")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Teste para listar datasets disponíveis no BigQuery
"""

import os
from google.cloud import bigquery
from google.oauth2 import service_account
from dotenv import load_dotenv

def main():
    print("🔍 Listando datasets disponíveis...")
    print("=" * 50)
    
    # Carregar variáveis de ambiente
    load_dotenv()
    
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
    credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    print(f"📊 Projeto: {project_id}")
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
        
        # Listar datasets
        print(f"\n🔍 Listando datasets no projeto {project_id}:")
        
        datasets = list(client.list_datasets())
        
        if datasets:
            print(f"\n📋 Encontrados {len(datasets)} datasets:")
            for i, dataset in enumerate(datasets, 1):
                print(f"   {i}. {dataset.dataset_id}")
                
                # Tentar listar tabelas do dataset
                try:
                    tables = list(client.list_tables(dataset.dataset_id))
                    if tables:
                        print(f"      Tabelas ({len(tables)}):")
                        for table in tables[:5]:  # Mostrar apenas as primeiras 5
                            print(f"        - {table.table_id}")
                        if len(tables) > 5:
                            print(f"        ... e mais {len(tables) - 5} tabelas")
                    else:
                        print(f"      (sem tabelas)")
                except Exception as e:
                    print(f"      ❌ Erro ao listar tabelas: {e}")
                
                print()  # Linha em branco
        else:
            print("❌ Nenhum dataset encontrado ou sem permissão para listar")
            
        return len(datasets) > 0
            
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Conseguimos acessar o BigQuery!")
        print("\n💡 Verifique se o dataset 'politica_estadual' está na lista acima.")
        print("   Se não estiver, você pode precisar:")
        print("   1. Criar o dataset")
        print("   2. Ajustar as permissões")
        print("   3. Verificar o nome correto do dataset")
    else:
        print("\n❌ Não conseguimos acessar o BigQuery.")
        print("   Verifique as permissões da service account no Google Cloud Console.")
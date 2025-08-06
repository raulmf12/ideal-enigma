#!/usr/bin/env python3
"""
Teste usando credenciais pessoais (sem service account)
"""

import os
from google.cloud import bigquery
from dotenv import load_dotenv

def main():
    print("🔍 Testando com credenciais pessoais...")
    print("=" * 50)
    
    # Carregar variáveis de ambiente
    load_dotenv()
    
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
    dataset_id = os.getenv('BIGQUERY_DATASET')
    table_id = os.getenv('BIGQUERY_TABLE')
    
    print(f"📊 Projeto: {project_id}")
    print(f"📊 Dataset: {dataset_id}")
    print(f"📊 Tabela: {table_id}")
    print("🔑 Usando credenciais padrão do sistema")
    
    try:
        # Usar credenciais padrão (sem service account)
        client = bigquery.Client(project=project_id)
        print("✅ Cliente BigQuery inicializado")
        
        # Listar datasets
        print(f"\n🔍 Listando datasets no projeto {project_id}:")
        
        datasets = list(client.list_datasets())
        
        if datasets:
            print(f"\n📋 Encontrados {len(datasets)} datasets:")
            dataset_found = False
            
            for i, dataset in enumerate(datasets, 1):
                print(f"   {i}. {dataset.dataset_id}")
                
                if dataset.dataset_id == dataset_id:
                    dataset_found = True
                    print(f"      ✅ Dataset '{dataset_id}' encontrado!")
                    
                    # Tentar listar tabelas do dataset
                    try:
                        tables = list(client.list_tables(dataset.dataset_id))
                        if tables:
                            print(f"      📋 Tabelas ({len(tables)}):")
                            table_found = False
                            
                            for table in tables:
                                print(f"        - {table.table_id}")
                                if table.table_id == table_id:
                                    table_found = True
                                    print(f"          ✅ Tabela '{table_id}' encontrada!")
                                    
                                    # Tentar acessar detalhes da tabela
                                    try:
                                        full_table = client.get_table(table.table_ref)
                                        print(f"          📊 Linhas: {full_table.num_rows:,}")
                                        print(f"          📊 Campos: {len(full_table.schema)}")
                                        
                                        # Mostrar alguns campos
                                        print(f"          📋 Primeiros campos:")
                                        for field in full_table.schema[:5]:
                                            print(f"            - {field.name} ({field.field_type})")
                                        
                                        return True
                                        
                                    except Exception as e:
                                        print(f"          ❌ Erro ao acessar detalhes: {e}")
                            
                            if not table_found:
                                print(f"      ❌ Tabela '{table_id}' não encontrada")
                                
                        else:
                            print(f"      ❌ Nenhuma tabela encontrada no dataset")
                            
                    except Exception as e:
                        print(f"      ❌ Erro ao listar tabelas: {e}")
            
            if not dataset_found:
                print(f"\n❌ Dataset '{dataset_id}' não encontrado")
                print("\n💡 Datasets disponíveis:")
                for dataset in datasets:
                    print(f"   - {dataset.dataset_id}")
                    
        else:
            print("❌ Nenhum dataset encontrado")
            
        return False
            
    except Exception as e:
        print(f"❌ Erro geral: {e}")
        
        if "default credentials" in str(e).lower():
            print("\n💡 Para usar credenciais pessoais, execute:")
            print("   gcloud auth application-default login")
            print("\n   Ou instale o gcloud CLI:")
            print("   https://cloud.google.com/sdk/docs/install")
            
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Conexão bem-sucedida!")
        print("\n💡 Próximos passos:")
        print("   1. Instalar dependências restantes: pip install streamlit plotly folium geopandas")
        print("   2. Executar aplicação: streamlit run app.py")
    else:
        print("\n❌ Conexão falhou.")
        print("\n💡 Opções para resolver:")
        print("   1. Seguir o guia: fix_permissions.md")
        print("   2. Usar credenciais pessoais: gcloud auth application-default login")
        print("   3. Verificar se dataset/tabela existem no BigQuery Console")
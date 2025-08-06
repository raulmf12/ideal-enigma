#!/usr/bin/env python3
"""
Verificar schema completo da tabela
"""

import os
from google.cloud import bigquery
from google.oauth2 import service_account
from dotenv import load_dotenv

def main():
    print("🔍 Verificando schema da tabela...")
    print("=" * 50)
    
    # Carregar variáveis de ambiente
    load_dotenv()
    
    project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
    dataset_id = os.getenv('BIGQUERY_DATASET')
    table_id = os.getenv('BIGQUERY_TABLE')
    credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    try:
        # Configurar credenciais
        credentials = service_account.Credentials.from_service_account_file(credentials_path)
        client = bigquery.Client(credentials=credentials, project=project_id)
        
        # Acessar tabela
        table_ref = f"{project_id}.{dataset_id}.{table_id}"
        table = client.get_table(table_ref)
        
        print(f"📊 Tabela: {table_ref}")
        print(f"📊 Linhas: {table.num_rows:,}")
        print(f"📊 Campos: {len(table.schema)}")
        
        print("\n📋 Schema completo:")
        for i, field in enumerate(table.schema, 1):
            print(f"   {i:2d}. {field.name:<25} ({field.field_type})")
        
        # Fazer uma query simples para ver alguns dados
        print("\n🔍 Amostra dos dados (primeiras 3 linhas):")
        query = f"""
        SELECT *
        FROM `{table_ref}`
        LIMIT 3
        """
        
        query_job = client.query(query)
        results = query_job.result()
        
        # Converter para DataFrame para visualização
        df = results.to_dataframe()
        
        if not df.empty:
            print("\n📋 Primeiras linhas:")
            for idx, row in df.iterrows():
                print(f"\n--- Linha {idx + 1} ---")
                for col in df.columns:
                    value = row[col]
                    if value is not None:
                        print(f"   {col}: {value}")
                break  # Mostrar apenas a primeira linha completa
        
        # Verificar se existem campos relacionados a candidatos e votos
        print("\n🔍 Campos relevantes encontrados:")
        relevant_fields = []
        for field in table.schema:
            name_lower = field.name.lower()
            if any(keyword in name_lower for keyword in ['candidat', 'vot', 'municip', 'partido', 'nome']):
                relevant_fields.append(field.name)
                print(f"   ✅ {field.name} ({field.field_type})")
        
        if not relevant_fields:
            print("   ⚠️  Nenhum campo relevante encontrado com nomes esperados")
            
        return True
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == "__main__":
    main()
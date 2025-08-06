#!/usr/bin/env python3
from bigquery_client import BigQueryClient
import pandas as pd
from dotenv import load_dotenv
import os

def main():
    load_dotenv()
    
    print("🔍 Testando nova configuração do BigQuery")
    print("=" * 60)
    
    # Mostrar configurações atuais
    print(f"Projeto: {os.getenv('GOOGLE_CLOUD_PROJECT_ID')}")
    print(f"Dataset: {os.getenv('BIGQUERY_DATASET')}")
    print(f"Tabela: {os.getenv('BIGQUERY_TABLE')}")
    print(f"Credenciais: {os.getenv('GOOGLE_APPLICATION_CREDENTIALS')}")
    
    try:
        client = BigQueryClient()
        
        # Testar conexão
        print("\n🔗 Testando conexão...")
        if client.test_connection():
            print("✅ Conexão estabelecida com sucesso!")
        else:
            print("❌ Falha na conexão")
            return
        
        # Verificar se a tabela existe e tem dados
        print("\n📊 Verificando dados na tabela...")
        query = f"""
        SELECT COUNT(*) as total_registros
        FROM `{client.get_table_reference()}`
        """
        
        result = client.client.query(query).result()
        total = list(result)[0].total_registros
        print(f"Total de registros na tabela: {total:,}")
        
        if total > 0:
            # Verificar estrutura da tabela
            print("\n🔍 Verificando estrutura da tabela...")
            query_estrutura = f"""
            SELECT *
            FROM `{client.get_table_reference()}`
            LIMIT 5
            """
            
            result_estrutura = client.client.query(query_estrutura).result()
            df_estrutura = result_estrutura.to_dataframe()
            
            print("Colunas disponíveis:")
            for col in df_estrutura.columns:
                print(f"  - {col}")
            
            print("\nPrimeiros 5 registros:")
            print(df_estrutura.to_string(index=False))
            
            # Verificar se há dados de MG e deputados
            print("\n🏛️ Verificando dados de deputados em MG...")
            query_mg = f"""
            SELECT 
                COUNT(*) as total,
                COUNT(DISTINCT cargo) as cargos_distintos,
                COUNT(DISTINCT sigla_uf) as ufs_distintas
            FROM `{client.get_table_reference()}`
            WHERE UPPER(sigla_uf) = 'MG'
            """
            
            result_mg = client.client.query(query_mg).result()
            row_mg = list(result_mg)[0]
            
            print(f"Registros de MG: {row_mg.total:,}")
            print(f"Cargos distintos: {row_mg.cargos_distintos}")
            print(f"UFs distintas: {row_mg.ufs_distintas}")
            
            # Listar cargos disponíveis
            print("\n📋 Cargos disponíveis:")
            query_cargos = f"""
            SELECT DISTINCT cargo, COUNT(*) as quantidade
            FROM `{client.get_table_reference()}`
            WHERE UPPER(sigla_uf) = 'MG'
            GROUP BY cargo
            ORDER BY quantidade DESC
            """
            
            result_cargos = client.client.query(query_cargos).result()
            df_cargos = result_cargos.to_dataframe()
            
            for _, row in df_cargos.iterrows():
                print(f"  - {row['cargo']}: {row['quantidade']:,} registros")
        
        else:
            print("❌ A tabela está vazia!")
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
from bigquery_client import BigQueryClient
import pandas as pd

def main():
    client = BigQueryClient()
    
    # Consulta direta sem agrupamento
    query = f"""
    SELECT 
        numero_candidato,
        titulo_eleitoral_candidato,
        sigla_partido,
        votos
    FROM `{client.get_table_reference()}`
    WHERE ano = 2022 
        AND UPPER(sigla_uf) = 'MG'
        AND UPPER(cargo) = 'DEPUTADO FEDERAL'
    ORDER BY votos DESC
    LIMIT 10
    """
    
    print("📊 Dados diretos do BigQuery (sem agrupamento):")
    print("=" * 60)
    
    result = client.client.query(query).result()
    df = result.to_dataframe()
    
    print(df.to_string(index=False))
    
    print("\n" + "=" * 60)
    print("📈 Agora com agrupamento (função original):")
    print("=" * 60)
    
    # Consulta com agrupamento (função original)
    df_agrupado = client.get_candidatos_mais_votados(10)
    print(df_agrupado.to_string(index=False))
    
    print("\n" + "=" * 60)
    print("🔍 Verificando candidatos específicos:")
    print("=" * 60)
    
    # Verificar candidato específico
    query_especifico = f"""
    SELECT 
        numero_candidato,
        titulo_eleitoral_candidato,
        sigla_partido,
        votos,
        id_municipio
    FROM `{client.get_table_reference()}`
    WHERE ano = 2022 
        AND UPPER(sigla_uf) = 'MG'
        AND UPPER(cargo) = 'DEPUTADO FEDERAL'
        AND numero_candidato = '22222'
    ORDER BY votos DESC
    LIMIT 5
    """
    
    result_esp = client.client.query(query_especifico).result()
    df_esp = result_esp.to_dataframe()
    
    print(f"Registros para candidato 22222:")
    print(df_esp.to_string(index=False))
    
    if not df_esp.empty:
        total_votos = df_esp['votos'].sum()
        print(f"\nTotal de votos para candidato 22222: {total_votos:,}")

if __name__ == "__main__":
    main()
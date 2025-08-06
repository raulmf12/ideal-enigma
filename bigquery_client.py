import os
from google.cloud import bigquery
from google.oauth2 import service_account
import pandas as pd
from dotenv import load_dotenv
from typing import Optional, List, Dict, Any
import json

load_dotenv()

# Mapeamento de códigos TSE para nomes de municípios
def carregar_municipios_tse() -> Dict[str, str]:
    """
    Carrega o mapeamento de códigos TSE para nomes de municípios do arquivo CSV
    Retorna um dicionário {codigo_tse: nome_municipio}
    """
    try:
        # Caminho para o arquivo CSV
        csv_path = os.path.join(os.path.dirname(__file__), 'municipios_brasileiros_tse.csv')
        
        # Carregar CSV
        df_municipios = pd.read_csv(csv_path)
        
        # Filtrar apenas municípios de MG
        df_mg = df_municipios[df_municipios['uf'] == 'MG']
        
        # Criar dicionário de mapeamento
        municipios_dict = {}
        for _, row in df_mg.iterrows():
            codigo_tse = str(row['codigo_tse']).zfill(5)  # Garantir 5 dígitos
            nome = row['nome_municipio']
            municipios_dict[codigo_tse] = nome
        
        return municipios_dict
        
    except Exception as e:
        print(f"Erro ao carregar municípios: {e}")
        return {}

def carregar_candidatos_mg() -> Dict[str, str]:
    """Carrega mapeamento de números para nomes de candidatos de MG"""
    try:
        # Caminho para o arquivo CSV (mesmo arquivo contém ambos os tipos)
        csv_path = os.path.join(os.path.dirname(__file__), 'CANDIDATOS-MG-2025-08-06T05_28_31.805Z.csv')
        
        # Ler o CSV com separador ponto e vírgula
        df = pd.read_csv(csv_path, sep=';')
        
        # Filtrar apenas deputados federais
        if 'Cargo' in df.columns:
            df = df[df['Cargo'].str.contains('DEPUTADO FEDERAL', case=False, na=False)]
        
        # Criar dicionário de número para nome
        candidatos_map = {}
        for _, row in df.iterrows():
            numero = str(row['Número'])
            nome = row['Nome']
            candidatos_map[numero] = nome
        
        return candidatos_map
        
    except Exception as e:
        print(f"Erro ao carregar candidatos: {e}")
        return {}

class BigQueryClient:
    """Cliente para interação com BigQuery para dados eleitorais de MG 2022"""
    
    def __init__(self):
        self.project_id = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
        self.dataset_id = os.getenv('BIGQUERY_DATASET')
        self.table_id = os.getenv('BIGQUERY_TABLE')
        self.credentials_path = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        
        if not all([self.project_id, self.dataset_id, self.table_id]):
            raise ValueError("Variáveis de ambiente do BigQuery não configuradas")
        
        # Configurar credenciais
        if self.credentials_path and os.path.exists(self.credentials_path):
            credentials = service_account.Credentials.from_service_account_file(self.credentials_path)
            self.client = bigquery.Client(credentials=credentials, project=self.project_id)
        else:
            # Usar credenciais padrão (ADC)
            self.client = bigquery.Client(project=self.project_id)
        
        # Carregar mapeamentos
        self.municipios_map = carregar_municipios_tse()
        self.candidatos_map = carregar_candidatos_mg()
    
    def get_table_reference(self) -> str:
        """Retorna a referência completa da tabela"""
        return f"{self.project_id}.{self.dataset_id}.{self.table_id}"
    
    def get_nome_municipio(self, codigo_tse: str) -> str:
        """Converte código TSE para nome do município"""
        codigo_padded = str(codigo_tse).zfill(5)
        return self.municipios_map.get(codigo_padded, f"Município {codigo_tse}")
    
    def adicionar_nomes_municipios(self, df: pd.DataFrame) -> pd.DataFrame:
        """Adiciona coluna com nomes dos municípios ao DataFrame"""
        if 'id_municipio_tse' in df.columns:
            df = df.copy()
            df['nome_municipio'] = df['id_municipio_tse'].apply(self.get_nome_municipio)
        return df
    
    def get_nome_candidato(self, numero_candidato: str) -> str:
        """Converte número do candidato para nome"""
        return self.candidatos_map.get(str(numero_candidato), f"Candidato {numero_candidato}")
    
    def adicionar_nomes_candidatos(self, df: pd.DataFrame) -> pd.DataFrame:
        """Adiciona coluna com nomes dos candidatos ao DataFrame"""
        if 'numero_candidato' in df.columns:
            df = df.copy()
            df['nome_candidato'] = df['numero_candidato'].apply(self.get_nome_candidato)
        return df
    
    def test_connection(self) -> bool:
        """Testa a conexão com o BigQuery"""
        try:
            query = f"SELECT COUNT(*) as total FROM `{self.get_table_reference()}` LIMIT 1"
            result = self.client.query(query).result()
            return True
        except Exception as e:
            print(f"Erro na conexão: {e}")
            return False
    
    def get_votos_por_municipio(self, id_municipio: Optional[str] = None):
        """
        Retorna votos agrupados por município
        """
        base_query = f"""
        SELECT 
            id_municipio,
            id_municipio_tse,
            numero_candidato,
            sequencial_candidato,
            titulo_eleitoral_candidato,
            sigla_partido,
            votos as total_votos
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE UPPER(cargo) = 'DEPUTADO FEDERAL'
        AND UPPER(sigla_uf) = 'MG'
        AND ano = 2022
        """
        
        if id_municipio:
            base_query += f" AND id_municipio = '{id_municipio}'"
        
        base_query += " ORDER BY votos DESC"
        
        result = self.client.query(base_query).result()
        df = result.to_dataframe()
        
        # Adicionar nomes dos municípios e candidatos
        df = self.adicionar_nomes_municipios(df)
        return self.adicionar_nomes_candidatos(df)
    
    def get_candidatos_mais_votados(self, limite: int = 20) -> pd.DataFrame:
        """Busca os candidatos mais votados"""
        query = f"""
        SELECT 
            numero_candidato,
            titulo_eleitoral_candidato,
            sigla_partido,
            SUM(votos) as total_votos
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE ano = 2022 
            AND UPPER(sigla_uf) = 'MG'
            AND UPPER(cargo) = 'DEPUTADO FEDERAL'
        GROUP BY numero_candidato, titulo_eleitoral_candidato, sigla_partido
        ORDER BY total_votos DESC
        LIMIT {limite}
        """
        
        result = self.client.query(query).result()
        df = result.to_dataframe()
        
        # Adicionar nomes dos candidatos
        return self.adicionar_nomes_candidatos(df)
    
    def get_votos_por_partido(self) -> pd.DataFrame:
        """Busca votos agrupados por partido"""
        query = f"""
        SELECT 
            sigla_partido,
            SUM(votos) as total_votos,
            COUNT(DISTINCT numero_candidato) as total_candidatos
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE ano = 2022
            AND UPPER(sigla_uf) = 'MG'
            AND UPPER(cargo) = 'DEPUTADO FEDERAL'
        GROUP BY sigla_partido
        ORDER BY total_votos DESC
        """
        
        result = self.client.query(query).result()
        return result.to_dataframe()
    
    def get_municipios_mg(self) -> pd.DataFrame:
        """Busca lista de municípios de MG"""
        query = f"""
        SELECT DISTINCT 
            id_municipio,
            id_municipio_tse,
            sigla_uf
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE ano = 2022
             AND UPPER(sigla_uf) = 'MG'
             AND UPPER(cargo) = 'DEPUTADO FEDERAL'
        ORDER BY id_municipio
        """
        
        result = self.client.query(query).result()
        df = result.to_dataframe()
        
        # Adicionar nomes dos municípios
        return self.adicionar_nomes_municipios(df)
    
    def get_votos_candidato_por_municipio(self, numero_candidato: str) -> pd.DataFrame:
        """Busca votos de um candidato específico por município com código IBGE"""
        query = f"""
        SELECT 
            id_municipio_tse,
            SUM(votos) as total_votos
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE ano = 2022
            AND UPPER(sigla_uf) = 'MG'
            AND UPPER(cargo) = 'DEPUTADO FEDERAL'
            AND numero_candidato = '{numero_candidato}'
        GROUP BY id_municipio_tse
        HAVING SUM(votos) > 0
        ORDER BY total_votos DESC
        """
        
        result = self.client.query(query).result()
        df = result.to_dataframe()
        
        if not df.empty:
            # Adicionar nomes dos municípios usando o mapeamento local
            df = self.adicionar_nomes_municipios(df)
            
            # Carregar dados do CSV para mapear códigos IBGE
            try:
                csv_path = os.path.join(os.path.dirname(__file__), 'municipios_brasileiros_tse.csv')
                municipios_df = pd.read_csv(csv_path)
                municipios_mg = municipios_df[municipios_df['uf'] == 'MG']
                
                # Criar mapeamento de código TSE para código IBGE
                tse_to_ibge = dict(zip(
                    municipios_mg['codigo_tse'].astype(str).str.zfill(5),
                    municipios_mg['codigo_ibge'].astype(str)
                ))
                
                # Adicionar código IBGE
                df['codigo_ibge'] = df['id_municipio_tse'].astype(str).str.zfill(5).map(tse_to_ibge)
                
            except Exception as e:
                print(f"Erro ao carregar códigos IBGE: {e}")
                # Se não conseguir carregar, usar o código TSE como fallback
                df['codigo_ibge'] = df['id_municipio_tse'].astype(str)
        
        return df
    
    def buscar_candidatos_por_nome(self, nome_busca: str) -> List[Dict[str, Any]]:
        """Busca candidatos por nome (busca parcial e case-insensitive)"""
        candidatos_encontrados = []
        nome_busca_upper = nome_busca.upper()
        
        # Buscar no mapeamento local de candidatos
        for numero, nome in self.candidatos_map.items():
            if nome_busca_upper in nome.upper():
                # Buscar informações adicionais do candidato no BigQuery
                query = f"""
                SELECT DISTINCT
                    numero_candidato,
                    sigla_partido
                FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
                WHERE ano = 2022 
                    AND UPPER(sigla_uf) = 'MG'
                    AND UPPER(cargo) = 'DEPUTADO FEDERAL'
                     AND numero_candidato = '{numero}'
                LIMIT 1
                """
                
                try:
                    result = self.client.query(query).result()
                    df = result.to_dataframe()
                    
                    if len(df) > 0:
                        candidatos_encontrados.append({
                            'numero_candidato': numero,
                            'nome_candidato': nome,
                            'sigla_partido': df.iloc[0]['sigla_partido']
                        })
                except Exception as e:
                    print(f"Erro ao buscar dados do candidato {numero}: {e}")
                    # Adicionar sem partido se houver erro
                    candidatos_encontrados.append({
                        'numero_candidato': numero,
                        'nome_candidato': nome,
                        'sigla_partido': 'N/A'
                    })
        
        # Ordenar por nome e limitar a 50 resultados
        candidatos_encontrados.sort(key=lambda x: x['nome_candidato'])
        return candidatos_encontrados[:50]
     
    def get_detalhes_candidato(self, numero_candidato: str) -> pd.DataFrame:
        """Busca detalhes de um candidato específico"""
        query = f"""
        SELECT 
            numero_candidato,
            sequencial_candidato,
            titulo_eleitoral_candidato,
            sigla_partido,
            id_municipio,
            id_municipio_tse,
            votos,
            resultado
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE ano = 2022
                     AND UPPER(sigla_uf) = 'MG'
                     AND UPPER(cargo) = 'DEPUTADO FEDERAL'
                     AND numero_candidato = '{numero_candidato}'
        ORDER BY votos DESC
        """
        
        result = self.client.query(query).result()
        df = result.to_dataframe()
        
        # Adicionar nomes dos municípios e candidatos
        df = self.adicionar_nomes_municipios(df)
        return self.adicionar_nomes_candidatos(df)
    
    def get_estatisticas_gerais(self) -> Dict[str, Any]:
        """Retorna estatísticas gerais dos dados eleitorais"""
        query = f"""
        SELECT 
            COUNT(DISTINCT sequencial_candidato) as total_candidatos,
            COUNT(DISTINCT id_municipio) as total_municipios,
            COUNT(DISTINCT sigla_partido) as total_partidos,
            SUM(votos) as total_votos
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE ano = 2022 
            AND UPPER(sigla_uf) = 'MG'
            AND UPPER(cargo) = 'DEPUTADO FEDERAL'
        """
        
        result = self.client.query(query).result()
        row = list(result)[0]
        return {
            'total_candidatos': row.total_candidatos,
            'total_municipios': row.total_municipios,
            'total_partidos': row.total_partidos,
            'total_votos': row.total_votos
        }
    
    def get_resumo_municipios(self) -> pd.DataFrame:
        """Retorna resumo de votos por município com nomes"""
        query = f"""
        SELECT 
            id_municipio,
            id_municipio_tse,
            SUM(votos) as total_votos,
            COUNT(DISTINCT numero_candidato) as total_candidatos
        FROM `{self.project_id}.{self.dataset_id}.{self.table_id}`
        WHERE ano = 2022
             AND UPPER(sigla_uf) = 'MG'
             AND UPPER(cargo) = 'DEPUTADO FEDERAL'
         GROUP BY id_municipio, id_municipio_tse
        ORDER BY total_votos DESC
        """
        
        result = self.client.query(query).result()
        df = result.to_dataframe()
        
        # Adicionar nomes dos municípios
        return self.adicionar_nomes_municipios(df)
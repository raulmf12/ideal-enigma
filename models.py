from dataclasses import dataclass
from datetime import date
from typing import Optional

@dataclass
class DadoEleitoral:
    """Modelo para representar um registro da tabela eleitoral"""
    ano: int
    turno: int
    id_eleicao: str
    tipo_eleicao: str
    data_eleicao: date
    sigla_uf: str
    id_municipio: str
    id_municipio_tse: str
    cargo: str
    numero_partido: str
    sigla_partido: str
    titulo_eleitoral_candidato: str
    sequencial_candidato: str
    numero_candidato: str
    resultado: str
    votos: int
    
    def __post_init__(self):
        """Validações após inicialização"""
        if self.ano != 2022:
            raise ValueError("Este sistema trabalha apenas com dados de 2022")
        
        if self.sigla_uf != 'MG':
            raise ValueError("Este sistema trabalha apenas com dados de MG")
        
        if self.cargo != 'DEPUTADO FEDERAL':
            raise ValueError("Este sistema trabalha apenas com deputados federais")
    
    @property
    def nome_candidato(self) -> str:
        """Retorna o nome do candidato formatado"""
        return self.titulo_eleitoral_candidato.title()
    
    @property
    def identificacao_completa(self) -> str:
        """Retorna identificação completa do candidato"""
        return f"{self.numero_candidato} - {self.nome_candidato} ({self.sigla_partido})"

@dataclass
class ResumoMunicipio:
    """Resumo dos dados eleitorais por município"""
    id_municipio: str
    id_municipio_tse: str
    total_candidatos: int
    total_votos: int
    candidato_mais_votado: str
    votos_candidato_mais_votado: int
    
@dataclass
class ResumoCandidato:
    """Resumo dos dados de um candidato"""
    numero_candidato: str
    nome: str
    sigla_partido: str
    total_votos: int
    total_municipios: int
    melhor_municipio: str
    votos_melhor_municipio: int
    resultado_final: str
    
@dataclass
class ResumoPartido:
    """Resumo dos dados por partido"""
    sigla_partido: str
    total_candidatos: int
    total_votos: int
    candidatos_eleitos: int
    percentual_votos: float
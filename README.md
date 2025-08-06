# 🗳️ Mapa Eleitoral - Deputados Federais MG 2022

Sistema de análise de dados eleitorais para deputados federais de Minas Gerais nas eleições de 2022, integrado com Google BigQuery.

## 📋 Funcionalidades

- **Conexão com BigQuery**: Integração direta com sua base de dados no Google Cloud
- **Análise de Candidatos**: Visualização dos candidatos mais votados
- **Análise por Partido**: Distribuição de votos e candidatos por partido
- **Análise por Município**: Detalhamento dos votos em cada município
- **Detalhes Individuais**: Análise específica de cada candidato
- **Interface Web**: Dashboard interativo com Streamlit

## 🏗️ Estrutura dos Dados

O sistema trabalha com uma tabela no BigQuery contendo os seguintes campos:

| Campo | Tipo | Descrição |
|-------|------|----------|
| ano | INTEGER | Ano da eleição (2022) |
| turno | INTEGER | Turno da eleição |
| id_eleicao | STRING | Identificador da eleição |
| tipo_eleicao | STRING | Tipo da eleição |
| data_eleicao | DATE | Data da eleição |
| sigla_uf | STRING | Sigla do estado (MG) |
| id_municipio | STRING | Identificador do município |
| id_municipio_tse | STRING | Código TSE do município |
| cargo | STRING | Cargo (DEPUTADO FEDERAL) |
| numero_partido | STRING | Número do partido |
| sigla_partido | STRING | Sigla do partido |
| titulo_eleitoral_candidato | STRING | Nome do candidato |
| sequencial_candidato | STRING | Sequencial do candidato |
| numero_candidato | STRING | Número do candidato |
| resultado | STRING | Resultado da eleição |
| votos | INTEGER | Quantidade de votos |

## 🚀 Instalação e Configuração

### 1. Pré-requisitos

- Python 3.8+
- Conta no Google Cloud Platform
- Dados eleitorais carregados no BigQuery

### 2. Instalação das Dependências

```bash
pip install -r requirements.txt
```

### 3. Configuração do BigQuery

#### 3.1. Credenciais do Google Cloud

Opção 1 - Arquivo de credenciais (recomendado):
1. Acesse o [Console do Google Cloud](https://console.cloud.google.com/)
2. Vá para "IAM & Admin" > "Service Accounts"
3. Crie uma nova conta de serviço ou use uma existente
4. Baixe o arquivo JSON das credenciais
5. Coloque o arquivo em um local seguro

Opção 2 - Credenciais padrão:
```bash
gcloud auth application-default login
```

#### 3.2. Configuração das Variáveis de Ambiente

1. Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

2. Edite o arquivo `.env` com suas informações:
```env
GOOGLE_CLOUD_PROJECT_ID=seu-projeto-id
BIGQUERY_DATASET=seu-dataset
BIGQUERY_TABLE=sua-tabela
GOOGLE_APPLICATION_CREDENTIALS=caminho/para/suas/credenciais.json
```

**Exemplo:**
```env
GOOGLE_CLOUD_PROJECT_ID=meu-projeto-eleitoral
BIGQUERY_DATASET=dados_eleitorais
BIGQUERY_TABLE=deputados_federais_mg_2022
GOOGLE_APPLICATION_CREDENTIALS=/Users/usuario/credenciais/service-account.json
```

### 4. Teste da Conexão

Antes de usar a aplicação, teste se tudo está configurado corretamente:

```bash
python test_connection.py
```

Este script irá:
- Verificar as variáveis de ambiente
- Testar a conexão com o BigQuery
- Mostrar estatísticas básicas dos dados
- Listar os top candidatos e partidos

## 🖥️ Uso da Aplicação

### Iniciando a Aplicação Web

```bash
streamlit run app.py
```

A aplicação será aberta no navegador em `http://localhost:8501`

### Funcionalidades Disponíveis

#### 📈 Visão Geral
- Estatísticas gerais dos dados
- Gráficos de distribuição por partido
- Métricas principais

#### 🏆 Candidatos Mais Votados
- Ranking dos candidatos por número de votos
- Filtro por quantidade de candidatos
- Visualização em tabela e gráfico

#### 🏛️ Análise por Partido
- Distribuição de votos entre partidos
- Número de candidatos por partido
- Gráfico de pizza com percentuais

#### 🏘️ Análise por Município
- Seleção de município específico
- Top candidatos em cada município
- Métricas locais

#### 👤 Detalhes do Candidato
- Busca por número do candidato
- Distribuição de votos por município
- Status da eleição (eleito/não eleito)

## 🔧 Uso Programático

Você também pode usar as classes diretamente em seus scripts:

```python
from bigquery_client import BigQueryClient

# Inicializar cliente
client = BigQueryClient()

# Obter candidatos mais votados
top_candidatos = client.get_candidatos_mais_votados(10)
print(top_candidatos)

# Obter votos por município
votos_bh = client.get_votos_por_municipio('31054')  # Belo Horizonte
print(votos_bh)

# Obter detalhes de um candidato
detalhes = client.get_detalhes_candidato('12345')
print(detalhes)
```

## 📊 Exemplos de Consultas

### Top 10 Candidatos Mais Votados
```python
top_10 = client.get_candidatos_mais_votados(10)
for _, candidato in top_10.iterrows():
    print(f"{candidato['titulo_eleitoral_candidato']} - {candidato['total_votos']:,} votos")
```

### Partidos com Mais Votos
```python
partidos = client.get_votos_por_partido()
print(partidos.head())
```

### Estatísticas Gerais
```python
stats = client.get_estatisticas_gerais()
print(f"Total de candidatos: {stats['total_candidatos']}")
print(f"Total de votos: {stats['total_votos']}")
```

## 🛠️ Estrutura do Projeto

```
Mapa Eleitoral/
├── app.py                 # Aplicação Streamlit principal
├── bigquery_client.py     # Cliente para BigQuery
├── models.py              # Modelos de dados
├── test_connection.py     # Script de teste
├── requirements.txt       # Dependências Python
├── .env.example          # Exemplo de configuração
├── .env                  # Configuração (não versionado)
└── README.md             # Este arquivo
```

## 🔒 Segurança

- **Nunca** commite o arquivo `.env` ou credenciais
- Use contas de serviço com permissões mínimas necessárias
- Mantenha as credenciais em local seguro
- Configure adequadamente as permissões do BigQuery

## 🐛 Solução de Problemas

### Erro de Conexão com BigQuery
1. Verifique se as credenciais estão corretas
2. Confirme se o projeto, dataset e tabela existem
3. Verifique as permissões da conta de serviço

### Erro "Table not found"
1. Confirme o nome da tabela no BigQuery
2. Verifique se o dataset está correto
3. Confirme se os dados estão carregados

### Dados não aparecem
1. Verifique se os filtros estão corretos (ano=2022, UF=MG, cargo=DEPUTADO FEDERAL)
2. Confirme se há dados na tabela
3. Execute o script de teste para diagnóstico

## 📝 Licença

Este projeto é de uso livre para fins educacionais e de análise de dados públicos.

## 🤝 Contribuição

Contribuições são bem-vindas! Sinta-se à vontade para:
- Reportar bugs
- Sugerir melhorias
- Adicionar novas funcionalidades
- Melhorar a documentação

---

**Desenvolvido para análise dos dados eleitorais de Minas Gerais 2022** 🗳️
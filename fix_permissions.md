# 🔧 Guia para Resolver Permissões do BigQuery

## 📋 Problema Identificado
A service account não possui as permissões necessárias para acessar o BigQuery. Com base nos testes realizados, identificamos que:

1. ❌ Não conseguimos listar datasets
2. ❌ Não conseguimos acessar tabelas
3. ❌ Erro 403: Access Denied

## 🎯 Solução: Configurar Roles Necessários

### Roles Obrigatórios
Para que o sistema funcione, a service account precisa de **pelo menos** estes roles:

1. **BigQuery User** (`roles/bigquery.user`)
   - Permite criar jobs e executar queries
   - Necessário para `bigquery.jobs.create`

2. **BigQuery Data Viewer** (`roles/bigquery.dataViewer`)
   - Permite ler dados das tabelas
   - Necessário para `bigquery.tables.get` e `bigquery.tables.getData`

### 📝 Passos para Configurar no Google Cloud Console

#### 1. Acessar o Console
- Vá para: https://console.cloud.google.com/
- Selecione o projeto: `flash-rope-368900`

#### 2. Navegar para IAM
- Menu lateral → **IAM & Admin** → **IAM**
- Ou acesse diretamente: https://console.cloud.google.com/iam-admin/iam

#### 3. Encontrar a Service Account
- Procure por: `flash-rope-368900-042f234c6640@flash-rope-368900.iam.gserviceaccount.com`
- Ou procure pelo nome da service account

#### 4. Adicionar Roles
- Clique no ✏️ (editar) ao lado da service account
- Clique em **+ ADD ANOTHER ROLE**
- Adicione os seguintes roles:
  - `BigQuery User`
  - `BigQuery Data Viewer`
- Clique em **SAVE**

### 🔄 Alternativa: Usar Role Mais Amplo
Se preferir uma configuração mais simples (mas com mais permissões):
- **BigQuery Admin** (`roles/bigquery.admin`) - inclui todas as permissões necessárias

## 🧪 Testar Após Configuração

Após configurar as permissões, execute:

```bash
# Ativar ambiente virtual
source venv/bin/activate

# Testar listagem de datasets
python test_datasets.py

# Testar acesso à tabela
python test_simple.py

# Testar conexão completa
python test_connection.py
```

## 📊 Verificar Dataset e Tabela

Se ainda houver problemas após configurar as permissões:

1. **Verificar se o dataset existe:**
   - Console BigQuery: https://console.cloud.google.com/bigquery
   - Procure por: `politica_estadual`

2. **Verificar se a tabela existe:**
   - Dentro do dataset `politica_estadual`
   - Procure por: `politica_estadual`

3. **Verificar estrutura esperada:**
   - A tabela deve ter campos como: `NM_MUNICIPIO`, `NM_CANDIDATO`, `QT_VOTOS_NOMINAIS`, etc.

## 🚀 Próximos Passos

Após resolver as permissões:

1. ✅ Testar conexão
2. 📦 Instalar Streamlit: `pip install streamlit plotly folium geopandas`
3. 🌐 Executar aplicação: `streamlit run app.py`

## 📞 Suporte

Se ainda houver problemas:
- Verifique se você é **Owner** ou **Editor** do projeto
- Confirme que está no projeto correto: `flash-rope-368900`
- Verifique se a service account não foi desabilitada
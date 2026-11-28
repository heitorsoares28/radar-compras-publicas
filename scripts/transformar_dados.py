
from pathlib import Path
import json
import pandas as pd

# Caminho do arquivo JSON de entrada
arquivo_json = Path("data/raw/contratacoes_teste.json")

# Ler o arquivo JSON
with arquivo_json.open("r", encoding="utf-8") as arquivo:
    dados = json.load(arquivo)

# Extrair a lista de contratações
registros = dados["resultado"]

print("Registros carregados:", len(registros))


# Converter a lista de registros em um DataFrame
df = pd.json_normalize(registros)

# Selecionar apenas as colunas relevantes para análise
colunas = [
    "numeroControlePNCP",
    "orgaoEntidadeRazaoSocial",
    "objetoCompra",
    "modalidadeNome",
    "unidadeOrgaoUfSigla",
    "unidadeOrgaoMunicipioNome",
    "valorTotalEstimado",
    "valorTotalHomologado",
    "situacaoCompraNomePncp",
    "dataPublicacaoPncp",
]

df = df[colunas]

# Converter data de publicação para formato datetime
df["dataPublicacaoPncp"] = pd.to_datetime(
    df["dataPublicacaoPncp"],
    errors="coerce"
)

# Padronizar nomes das colunas
df = df.rename(columns={
    "numeroControlePNCP": "numero_controle_pncp",
    "orgaoEntidadeRazaoSocial": "orgao_razao_social",
    "objetoCompra": "objeto_compra",
    "modalidadeNome": "modalidade",
    "unidadeOrgaoUfSigla": "uf",
    "unidadeOrgaoMunicipioNome": "municipio",
    "valorTotalEstimado": "valor_total_estimado",
    "valorTotalHomologado": "valor_total_homologado",
    "situacaoCompraNomePncp": "situacao_compra",
    "dataPublicacaoPncp": "data_publicacao"
})

print("\nTabela criada:")
print(df.head())

print("\nDimensão da tabela:")
print(df.shape)


# Criar pasta para os dados transformados
pasta_saida = Path("data/processed")
pasta_saida.mkdir(parents=True, exist_ok=True)

# Salvar a tabela em CSV
arquivo_csv = pasta_saida / "contratacoes_3_paginas.csv"

df.to_csv(
    arquivo_csv,
    index=False,
    encoding="utf-8-sig"
)

print("\nArquivo CSV salvo em:", arquivo_csv)

print("\n--- Validação dos dados ---")

# Verificar valores ausentes
print("\nValores ausentes por coluna:")
print(df.isna().sum())

# Verificar registros duplicados
duplicados = df["numero_controle_pncp"].duplicated().sum()
print("\nRegistros duplicados:", duplicados)

# Verificar estatísticas dos valores
print("\nEstatísticas dos valores:")
print(df[["valor_total_estimado", "valor_total_homologado"]].describe())

# Investigar contratações com valor estimado igual a zero
df_valor_zero = df[df["valor_total_estimado"] == 0]

print("\nContratações com valor estimado igual a zero:")
print(
    df_valor_zero[
        [
            "numero_controle_pncp",
            "orgao_razao_social",
            "objeto_compra",
            "valor_total_estimado",
        ]
    ]
)

print("\nQuantidade de valores estimados iguais a zero:")
print(len(df_valor_zero))
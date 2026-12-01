
from pathlib import Path
import json
import pandas as pd


# ==================================================
# 1. CONFIGURAÇÃO DOS ARQUIVOS
# ==================================================

ARQUIVO_ENTRADA = Path("data/raw/contratacoes_teste.json")
PASTA_SAIDA = Path("data/processed")
ARQUIVO_SAIDA = PASTA_SAIDA / "contratacoes_3_paginas.csv"


# ==================================================
# 2. FUNÇÃO DE TRANSFORMAÇÃO
# ==================================================

def executar_transformacao():

    print("\nIniciando transformação dos dados.")

    # Ler o arquivo JSON
    if not ARQUIVO_ENTRADA.exists():
        raise FileNotFoundError(
            f"Arquivo JSON não encontrado: {ARQUIVO_ENTRADA}"
        )

    with ARQUIVO_ENTRADA.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    registros = dados["resultado"]

    print("Registros carregados:", len(registros))

    # Converter registros em DataFrame
    df = pd.json_normalize(registros)

    # Selecionar colunas relevantes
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

    df = df[colunas].copy()

    # Converter data de publicação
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

    # Salvar CSV
    PASTA_SAIDA.mkdir(parents=True, exist_ok=True)

    df.to_csv(
        ARQUIVO_SAIDA,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nArquivo CSV salvo em:", ARQUIVO_SAIDA)

    # Análises exploratórias
    print("\n--- Análise exploratória dos dados ---")

    print("\nValores ausentes por coluna:")
    print(df.isna().sum())

    duplicados = df["numero_controle_pncp"].duplicated().sum()
    print("\nRegistros duplicados:", duplicados)

    print("\nEstatísticas dos valores:")
    print(
        df[
            ["valor_total_estimado", "valor_total_homologado"]
        ].describe()
    )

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

    print("\nTransformação concluída com sucesso.")

    return df


# ==================================================
# 3. EXECUÇÃO INDIVIDUAL
# ==================================================

if __name__ == "__main__":
    executar_transformacao()

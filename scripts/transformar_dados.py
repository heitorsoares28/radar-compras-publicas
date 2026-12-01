
from pathlib import Path
import json
import pandas as pd


# ==================================================
# 1. CONFIGURAÇÃO DOS ARQUIVOS
# ==================================================

PASTA_BRONZE = Path("data/bronze/contratacoes")
PASTA_SILVER = Path("data/silver/contratacoes")

# ==================================================
# 2. LOCALIZAR ÚLTIMA EXECUÇÃO BRONZE
# ==================================================

def localizar_ultima_execucao():

    execucoes = list(
        PASTA_BRONZE.glob(
            "ano=*/mes=*/dia=*/execucao_*"
        )
    )

    if not execucoes:
        raise FileNotFoundError(
            "Nenhuma execução encontrada na camada Bronze."
        )

    ultima_execucao = max(
        execucoes,
        key=lambda pasta: pasta.name
    )

    arquivo_dados = ultima_execucao / "dados.json"
    arquivo_metadados = ultima_execucao / "metadados.json"

    if not arquivo_dados.exists():
        raise FileNotFoundError(
            f"Arquivo de dados não encontrado: {arquivo_dados}"
        )

    if not arquivo_metadados.exists():
        raise FileNotFoundError(
            f"Arquivo de metadados não encontrado: {arquivo_metadados}"
        )

    print("Execução Bronze selecionada:", ultima_execucao)

    return arquivo_dados, arquivo_metadados

# ==================================================
# 3. FUNÇÃO DE TRANSFORMAÇÃO
# ==================================================

def executar_transformacao():

    print("\nIniciando transformação dos dados.")

    # Localizar arquivos da última execução Bronze
    arquivo_dados, arquivo_metadados = localizar_ultima_execucao()

    # Ler dados brutos
    with arquivo_dados.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    # Ler metadados da extração
    with arquivo_metadados.open("r", encoding="utf-8") as arquivo:
        metadados = json.load(arquivo)

    registros = dados["resultado"]

    print("ID da execução:", metadados["id_execucao"])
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

    # Adicionar identificador da execução de origem
    df["id_execucao"] = metadados["id_execucao"]

    # Criar diretório da execução na Silver
    pasta_saida = PASTA_SILVER / metadados["id_execucao"]
    pasta_saida.mkdir(parents=True, exist_ok=True)

    # Definir caminho do arquivo Parquet
    arquivo_saida = pasta_saida / "contratacoes.parquet"

    # Salvar dados tratados em Parquet
    df.to_parquet(
        arquivo_saida,
        engine="pyarrow",
        index=False,
        compression="snappy"
    )

    print("\nArquivo Parquet salvo em:", arquivo_saida)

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
# 4. EXECUÇÃO INDIVIDUAL
# ==================================================

if __name__ == "__main__":
    executar_transformacao()

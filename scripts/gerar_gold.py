
# ==================================================
# 1. IMPORTAÇÃO DOS MÓDULOS
# ==================================================

from pathlib import Path
import pandas as pd


# ==================================================
# 2. CONFIGURAÇÃO DOS DIRETÓRIOS
# ==================================================

PASTA_SILVER = Path("data/silver/contratacoes")
PASTA_GOLD = Path("data/gold/contratacoes")


# ==================================================
# 3. LOCALIZAR ÚLTIMA EXECUÇÃO SILVER
# ==================================================

def localizar_ultima_execucao():

    execucoes = list(PASTA_SILVER.glob("execucao_*"))

    if not execucoes:
        raise FileNotFoundError(
            "Nenhuma execução Silver encontrada."
        )

    ultima_execucao = max(
        execucoes,
        key=lambda pasta: pasta.name
    )

    arquivo_parquet = (
        ultima_execucao / "contratacoes.parquet"
    )

    if not arquivo_parquet.exists():
        raise FileNotFoundError(
            f"Arquivo Silver não encontrado: {arquivo_parquet}"
        )

    print(f"\nExecução Silver selecionada: {ultima_execucao}")

    return arquivo_parquet, ultima_execucao.name


# ==================================================
# 4. CARREGAR DADOS SILVER
# ==================================================

def carregar_dados(arquivo_parquet):

    df = pd.read_parquet(arquivo_parquet)

    print("\nDados Silver carregados.")
    print(f"Registros: {len(df)}")
    print(f"Colunas: {len(df.columns)}")

    return df


# ==================================================
# 5. GERAR TABELA GOLD POR UF
# ==================================================

def gerar_contratacoes_por_uf(df):

    print("\nGerando tabela de contratações por UF...")

    df_gold = (
        df.groupby("uf", dropna=False)
        .agg(
            quantidade_contratacoes=(
                "numero_controle_pncp",
                "count"
            ),
            valor_total_estimado=(
                "valor_total_estimado",
                "sum"
            ),
            valor_total_homologado=(
                "valor_total_homologado",
                lambda serie: serie.sum(min_count=1)
            )
        )
        .reset_index()
    )

    df_gold = df_gold.sort_values(
        by="quantidade_contratacoes",
        ascending=False
    )

    print("\nPrévia da tabela Gold:")
    print(df_gold)

    return df_gold


# ==================================================
# GERAR TABELA GOLD POR MODALIDADE
# ==================================================

def gerar_contratacoes_por_modalidade(df):

    print("\nGerando tabela de contratações por modalidade...")

    df_gold = (
        df.groupby("modalidade", dropna=False)
        .agg(
            quantidade_contratacoes=(
                "numero_controle_pncp",
                "count"
            ),
            valor_total_estimado=(
                "valor_total_estimado",
                "sum"
            ),
            valor_total_homologado=(
                "valor_total_homologado",
                lambda serie: serie.sum(min_count=1)
            )
        )
        .reset_index()
    )

    df_gold = df_gold.sort_values(
        by="quantidade_contratacoes",
        ascending=False
    )

    print("\nPrévia da tabela Gold por modalidade:")
    print(df_gold)

    return df_gold

# ==================================================
# GERAR TABELA GOLD POR PERÍODO
# ==================================================

def gerar_contratacoes_por_periodo(df):

    print("\nGerando tabela de contratações por período...")

    df = df.copy()

    df["ano_mes"] = (
        df["data_publicacao"]
        .dt.to_period("M")
        .astype(str)
    )

    df_gold = (
        df.groupby("ano_mes", dropna=False)
        .agg(
            quantidade_contratacoes=(
                "numero_controle_pncp",
                "count"
            ),
            valor_total_estimado=(
                "valor_total_estimado",
                "sum"
            ),
            valor_total_homologado=(
                "valor_total_homologado",
                lambda serie: serie.sum(min_count=1)
            )
        )
        .reset_index()
    )

    df_gold = df_gold.sort_values(
        by="ano_mes"
    )

    print("\nPrévia da tabela Gold por período:")
    print(df_gold)

    return df_gold

# ==================================================
# 6. SALVAR TABELA GOLD
# ==================================================


def salvar_tabela_gold(df_gold, id_execucao, nome_arquivo):

    pasta_saida = PASTA_GOLD / id_execucao

    pasta_saida.mkdir(
        parents=True,
        exist_ok=True
    )

    arquivo_saida = pasta_saida / nome_arquivo

    df_gold.to_parquet(
        arquivo_saida,
        engine="pyarrow",
        index=False,
        compression="snappy"
    )

    print(f"\nTabela Gold salva em: {arquivo_saida}")


# ==================================================
# 7. EXECUTAR PROCESSAMENTO GOLD
# ==================================================

def executar_gold():

    print("\nIniciando geração da camada Gold.")

    arquivo_parquet, id_execucao = (
        localizar_ultima_execucao()
    )

    df = carregar_dados(arquivo_parquet)
    
    df_gold_uf = gerar_contratacoes_por_uf(df)

    salvar_tabela_gold(
        df_gold_uf,
        id_execucao,
        "contratacoes_por_uf.parquet"
    )

    df_gold_modalidade = gerar_contratacoes_por_modalidade(df)

    salvar_tabela_gold(
        df_gold_modalidade,
        id_execucao,
        "contratacoes_por_modalidade.parquet"
    )

    df_gold_periodo = gerar_contratacoes_por_periodo(df)

    salvar_tabela_gold(
        df_gold_periodo,
        id_execucao,
        "contratacoes_por_periodo.parquet"
    )

# ==================================================
# 8. EXECUÇÃO PRINCIPAL
# ==================================================

if __name__ == "__main__":
    executar_gold()

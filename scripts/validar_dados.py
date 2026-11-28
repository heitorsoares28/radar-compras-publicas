
from pathlib import Path
import pandas as pd


# ==================================================
# 1. CONFIGURAÇÕES
# ==================================================

ARQUIVO_ENTRADA = Path(
    "data/processed/contratacoes_3_paginas.csv"
)

ARQUIVO_SAIDA = Path(
    "data/processed/relatorio_qualidade.csv"
)


# ==================================================
# 2. CARREGAMENTO DOS DADOS
# ==================================================

def carregar_dados():

    if not ARQUIVO_ENTRADA.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {ARQUIVO_ENTRADA}"
        )

    df = pd.read_csv(
        ARQUIVO_ENTRADA,
        encoding="utf-8-sig"
    )

    print(f"Registros carregados: {len(df)}")

    return df


# ==================================================
# 3. VALIDAÇÃO DA QUALIDADE DOS DADOS
# ==================================================

def validar_dados(df):

    problemas = []

    # Identificador PNCP ausente
    identificador_ausente = (
        df["numero_controle_pncp"].isna()
        | (df["numero_controle_pncp"].astype(str).str.strip() == "")
    )

    # Identificador PNCP duplicado
    identificador_duplicado = (
        df["numero_controle_pncp"].duplicated(keep=False)
    )

    # Data de publicação inválida
    data_publicacao = pd.to_datetime(
        df["data_publicacao"],
        errors="coerce"
    )

    data_invalida = data_publicacao.isna()

    # Valor estimado ausente ou negativo
    valor_estimado_invalido = (
        df["valor_total_estimado"].isna()
        | (df["valor_total_estimado"] < 0)
    )

    # Valor homologado negativo
    valor_homologado_invalido = (
        df["valor_total_homologado"] < 0
    )

    # Montar relatório
    validacoes = {
        "identificador_ausente": identificador_ausente,
        "identificador_duplicado": identificador_duplicado,
        "data_publicacao_invalida": data_invalida,
        "valor_estimado_invalido": valor_estimado_invalido,
        "valor_homologado_negativo": valor_homologado_invalido,
    }

    for nome, resultado in validacoes.items():

        quantidade = resultado.sum()

        problemas.append({
            "validacao": nome,
            "registros_com_problema": quantidade,
            "status": (
                "APROVADO"
                if quantidade == 0
                else "REPROVADO"
            )
        })

    return pd.DataFrame(problemas)


# ==================================================
# 4. EXECUÇÃO PRINCIPAL
# ==================================================

if __name__ == "__main__":

    df = carregar_dados()

    relatorio = validar_dados(df)

    print("\n--- RELATÓRIO DE QUALIDADE ---")

    print(relatorio.to_string(index=False))

    ARQUIVO_SAIDA.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    relatorio.to_csv(
        ARQUIVO_SAIDA,
        index=False,
        encoding="utf-8-sig"
    )

    print(
        f"\nRelatório salvo em: {ARQUIVO_SAIDA}"
    )

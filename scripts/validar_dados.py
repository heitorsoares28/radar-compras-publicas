
from pathlib import Path
import pandas as pd


# ==================================================
# 1. CONFIGURAÇÕES
# ==================================================

ARQUIVO_ENTRADA = Path(
    "data/processed/contratacoes_3_paginas.csv"
)

ARQUIVO_RESUMO = Path(
    "data/processed/relatorio_qualidade.csv"
)

ARQUIVO_DETALHADO = Path(
    "data/processed/contratacoes_com_problemas.csv"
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

    identificador = (
        df["numero_controle_pncp"]
        .astype("string")
        .str.strip()
    )

    valor_estimado = pd.to_numeric(
        df["valor_total_estimado"],
        errors="coerce"
    )

    valor_homologado = pd.to_numeric(
        df["valor_total_homologado"],
        errors="coerce"
    )

    data_publicacao = pd.to_datetime(
        df["data_publicacao"],
        errors="coerce"
    )

    # Regras de qualidade

    identificador_ausente = (
        identificador.isna()
        | identificador.eq("")
    )

    identificador_duplicado = (
        identificador.notna()
        & identificador.ne("")
        & identificador.duplicated(keep=False)
    )

    data_invalida = data_publicacao.isna()

    valor_estimado_ausente = valor_estimado.isna()

    valor_estimado_negativo = (
        valor_estimado.notna()
        & (valor_estimado < 0)
    )

    valor_estimado_zero = (
        valor_estimado.notna()
        & (valor_estimado == 0)
    )

    valor_homologado_negativo = (
        valor_homologado.notna()
        & (valor_homologado < 0)
    )

    valor_homologado_ausente = valor_homologado.isna()

    # Organizar as validações

    validacoes = {
        "identificador_ausente": identificador_ausente,
        "identificador_duplicado": identificador_duplicado,
        "data_publicacao_invalida": data_invalida,
        "valor_estimado_ausente": valor_estimado_ausente,
        "valor_estimado_negativo": valor_estimado_negativo,
        "valor_estimado_igual_a_zero": valor_estimado_zero,
        "valor_homologado_negativo": valor_homologado_negativo,
        "valor_homologado_ausente": valor_homologado_ausente,
    }

    classificacoes = {
        "identificador_ausente": "ERRO",
        "identificador_duplicado": "ERRO",
        "data_publicacao_invalida": "ERRO",
        "valor_estimado_ausente": "ERRO",
        "valor_estimado_negativo": "ERRO",
        "valor_estimado_igual_a_zero": "ALERTA",
        "valor_homologado_negativo": "ERRO",
        "valor_homologado_ausente": "INFO",
    }
    
    # ==================================================
    # 4. GERAR RESUMO DAS VALIDAÇÕES
    # ==================================================

    resumo = []

    for nome, resultado in validacoes.items():

        quantidade = int(resultado.sum())
        severidade = classificacoes[nome]

        if quantidade == 0:
            status = "APROVADO"

        elif severidade == "ERRO":
            status = "REPROVADO"

        elif severidade == "ALERTA":
            status = "ATENCAO"

        else:
            status = "INFORMATIVO"

        resumo.append({
            "validacao": nome,
            "severidade": severidade,
            "registros_com_ocorrencia": quantidade,
            "resultado": status
        })

    df_resumo = pd.DataFrame(resumo)

    # ==================================================
    # 5. IDENTIFICAR REGISTROS COM OCORRÊNCIAS
    # ==================================================

    ocorrencias = [[] for _ in range(len(df))]
    criticidades = [[] for _ in range(len(df))]

    for nome, resultado in validacoes.items():

        classificacao = classificacoes[nome]

        for posicao, possui_ocorrencia in enumerate(resultado):

            if possui_ocorrencia:
                ocorrencias[posicao].append(nome)
                criticidades[posicao].append(classificacao)

    df_detalhado = df.loc[
        [len(lista) > 0 for lista in ocorrencias]
    ].copy()

    if not df_detalhado.empty:

        posicoes_com_ocorrencia = [
            i for i, lista in enumerate(ocorrencias)
            if len(lista) > 0
        ]

        criticidade_final = []

        for posicao in posicoes_com_ocorrencia:

            classificacoes_registro = criticidades[posicao]

            if "ERRO" in classificacoes_registro:
                criticidade_final.append("ERRO")

            elif "ALERTA" in classificacoes_registro:
                criticidade_final.append("ALERTA")

            else:
                criticidade_final.append("INFO")

        df_detalhado["criticidade"] = criticidade_final

        df_detalhado["ocorrencias"] = [
            "; ".join(ocorrencias[posicao])
            for posicao in posicoes_com_ocorrencia
        ]

    return df_resumo, df_detalhado


# ==================================================
# 6. SALVAR RELATÓRIOS
# ==================================================

def salvar_relatorios(df_resumo, df_detalhado):

    ARQUIVO_RESUMO.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df_resumo.to_csv(
        ARQUIVO_RESUMO,
        index=False,
        encoding="utf-8-sig"
    )

    df_detalhado.to_csv(
        ARQUIVO_DETALHADO,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nResumo salvo em: {ARQUIVO_RESUMO}")
    print(f"Detalhamento salvo em: {ARQUIVO_DETALHADO}")


# ==================================================
# 7. EXECUÇÃO DA VALIDAÇÃO
# ==================================================

def executar_validacao():

    print("\nIniciando validação da qualidade dos dados.")

    df = carregar_dados()

    resumo, detalhado = validar_dados(df)

    print("\n--- RESUMO DE QUALIDADE ---")
    print(resumo.to_string(index=False))

    print("\n--- REGISTROS COM OCORRÊNCIAS ---")

    if detalhado.empty:
        print("Nenhuma ocorrência identificada.")

    else:
        colunas_exibicao = [
            "numero_controle_pncp",
            "criticidade",
            "ocorrencias"
        ]

        print(
            detalhado[colunas_exibicao].to_string(index=False)
        )

    salvar_relatorios(resumo, detalhado)

    print("\nValidação concluída com sucesso.")

    return resumo, detalhado


# ==================================================
# 8. EXECUÇÃO INDIVIDUAL
# ==================================================

if __name__ == "__main__":
    executar_validacao()

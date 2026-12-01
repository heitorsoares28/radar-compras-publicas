
from pathlib import Path
import pandas as pd


# ==================================================
# 1. CONFIGURAÇÕES
# ==================================================

PASTA_SILVER = Path("data/silver/contratacoes")

# ==================================================
# 2. LOCALIZAR ÚLTIMA EXECUÇÃO SILVER
# ==================================================

def localizar_ultima_execucao():

    execucoes = list(
        PASTA_SILVER.glob("execucao_*")
    )

    if not execucoes:
        raise FileNotFoundError(
            "Nenhuma execução encontrada na camada Silver."
        )

    ultima_execucao = max(
        execucoes,
        key=lambda pasta: pasta.name
    )

    arquivo_entrada = ultima_execucao / "contratacoes.parquet"

    if not arquivo_entrada.exists():
        raise FileNotFoundError(
            f"Arquivo Parquet não encontrado: {arquivo_entrada}"
        )

    pasta_relatorios = ultima_execucao / "qualidade"

    print("Execução Silver selecionada:", ultima_execucao)

    return arquivo_entrada, pasta_relatorios

# ==================================================
# 3. CARREGAMENTO DOS DADOS
# ==================================================

def carregar_dados(arquivo_entrada):

    if not arquivo_entrada.exists():
        raise FileNotFoundError(
            f"Arquivo não encontrado: {arquivo_entrada}"
        )

    df = pd.read_parquet(arquivo_entrada)

    print(f"Registros carregados: {len(df)}")
    print(f"Colunas carregadas: {len(df.columns)}")

    return df

# ==================================================
# 4. VALIDAÇÃO DA QUALIDADE DOS DADOS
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
    # 5. GERAR RESUMO DAS VALIDAÇÕES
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
    # 6. IDENTIFICAR REGISTROS COM OCORRÊNCIAS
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
# 7. SALVAR RELATÓRIOS
# ==================================================

def salvar_relatorios(df_resumo, df_detalhado, pasta_relatorios):

    pasta_relatorios.mkdir(
        parents=True,
        exist_ok=True
    )

    arquivo_resumo = pasta_relatorios / "resumo_qualidade.csv"

    arquivo_detalhado = (
        pasta_relatorios / "contratacoes_com_problemas.csv"
    )

    df_resumo.to_csv(
        arquivo_resumo,
        index=False,
        encoding="utf-8-sig"
    )

    df_detalhado.to_csv(
        arquivo_detalhado,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"\nResumo salvo em: {arquivo_resumo}")
    print(f"Detalhamento salvo em: {arquivo_detalhado}")


# ==================================================
# 8. EXECUÇÃO DA VALIDAÇÃO
# ==================================================

def executar_validacao():

    print("\nIniciando validação da qualidade dos dados.")

    # Localizar última execução Silver
    arquivo_entrada, pasta_relatorios = localizar_ultima_execucao()

    # Carregar dados Parquet
    df = carregar_dados(arquivo_entrada)

    # Executar regras de qualidade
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

    # Salvar relatórios da execução
    salvar_relatorios(
        resumo,
        detalhado,
        pasta_relatorios
    )

    print("\nValidação concluída com sucesso.")

    return resumo, detalhado

# ==================================================
# 9. EXECUÇÃO INDIVIDUAL
# ==================================================

if __name__ == "__main__":
    executar_validacao()


# ==================================================
# 1. IMPORTAÇÃO DOS MÓDULOS
# ==================================================

from extrair_dados import executar_extracao
from transformar_dados import executar_transformacao
from validar_dados import executar_validacao
from gerar_gold import executar_gold

# ==================================================
# 2. QUALITY GATE
# ==================================================

def executar_quality_gate(resumo):

    print("\n" + "=" * 50)
    print("QUALITY GATE - VERIFICAÇÃO DA QUALIDADE")
    print("=" * 50)

    # Identificar regras classificadas como ERRO
    # que possuem pelo menos uma ocorrência

    erros = resumo[
        (resumo["severidade"] == "ERRO")
        & (resumo["registros_com_ocorrencia"] > 0)
    ]

    # Identificar alertas
    alertas = resumo[
        (resumo["severidade"] == "ALERTA")
        & (resumo["registros_com_ocorrencia"] > 0)
    ]

    # Identificar informações
    informacoes = resumo[
        (resumo["severidade"] == "INFO")
        & (resumo["registros_com_ocorrencia"] > 0)
    ]

    # Exibir alertas
    if not alertas.empty:
        print("\nATENÇÃO: Foram encontrados alertas.")

        print(
            alertas[
                ["validacao", "registros_com_ocorrencia"]
            ].to_string(index=False)
        )

    # Exibir informações
    if not informacoes.empty:
        print("\nINFORMAÇÕES: Ocorrências informativas.")

        print(
            informacoes[
                ["validacao", "registros_com_ocorrencia"]
            ].to_string(index=False)
        )

    # Reprovar pipeline caso existam erros críticos
    if not erros.empty:

        print("\nQUALITY GATE REPROVADO!")

        print(
            erros[
                ["validacao", "registros_com_ocorrencia"]
            ].to_string(index=False)
        )

        raise SystemExit(
            "Pipeline interrompido: existem erros críticos."
        )

    # Aprovar pipeline quando não houver erros críticos
    print("\nQUALITY GATE APROVADO!")

    print("Nenhum erro crítico foi identificado.")

# ==================================================
# 3. ORQUESTRAÇÃO DO PIPELINE
# ==================================================

def executar_pipeline():

    print("\n" + "=" * 50)
    print("INICIANDO PIPELINE - RADAR DE COMPRAS PÚBLICAS")
    print("=" * 50)

    # ETAPA 1: EXTRAÇÃO
    print("\n[ETAPA 1/5] EXTRAÇÃO DOS DADOS")

    executar_extracao()

    print("\nExtração finalizada.")

    # ETAPA 2: TRANSFORMAÇÃO
    print("\n[ETAPA 2/5] TRANSFORMAÇÃO DOS DADOS")

    executar_transformacao()

    print("\nTransformação finalizada.")

    # ETAPA 3: VALIDAÇÃO
    print("\n[ETAPA 3/5] VALIDAÇÃO DA QUALIDADE")

    resumo, detalhado = executar_validacao()

    print("\nValidação finalizada.")

    # ETAPA 4: QUALITY GATE
    print("\n[ETAPA 4/5] QUALITY GATE")

    executar_quality_gate(resumo)

    # ETAPA 5: GERAÇÃO GOLD
    print("\n[ETAPA 5/5] GERAÇÃO DA CAMADA GOLD")

    executar_gold()

    print("\nCamada Gold finalizada.")

    # CONCLUSÃO
    print("\n" + "=" * 50)
    print("PIPELINE EXECUTADO COM SUCESSO!")
    print("=" * 50)

# ==================================================
# 4. EXECUÇÃO PRINCIPAL
# ==================================================

if __name__ == "__main__":
    executar_pipeline()

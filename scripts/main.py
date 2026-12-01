
# ==================================================
# 1. IMPORTAÇÃO DOS MÓDULOS
# ==================================================

from extrair_dados import executar_extracao
from transformar_dados import executar_transformacao
from validar_dados import executar_validacao


# ==================================================
# 2. ORQUESTRAÇÃO DO PIPELINE
# ==================================================

def executar_pipeline():

    print("\n" + "=" * 50)
    print("INICIANDO PIPELINE - RADAR DE COMPRAS PÚBLICAS")
    print("=" * 50)

    # ETAPA 1: EXTRAÇÃO
    print("\n[ETAPA 1/3] EXTRAÇÃO DOS DADOS")

    executar_extracao()

    print("\nExtração finalizada.")

    # ETAPA 2: TRANSFORMAÇÃO
    print("\n[ETAPA 2/3] TRANSFORMAÇÃO DOS DADOS")

    executar_transformacao()

    print("\nTransformação finalizada.")

    # ETAPA 3: VALIDAÇÃO
    print("\n[ETAPA 3/3] VALIDAÇÃO DA QUALIDADE")

    executar_validacao()

    print("\nValidação finalizada.")

    # CONCLUSÃO
    print("\n" + "=" * 50)
    print("PIPELINE EXECUTADO COM SUCESSO!")
    print("=" * 50)


# ==================================================
# 3. EXECUÇÃO PRINCIPAL
# ==================================================

if __name__ == "__main__":
    executar_pipeline()

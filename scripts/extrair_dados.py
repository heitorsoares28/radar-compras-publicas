from datetime import datetime
from pathlib import Path
import json
import logging
import time
import requests
import uuid

from config import (
    URL,
    PARAMETROS,
    LIMITE_PAGINAS,
    MAX_TENTATIVAS,
    TIMEOUT,
    INTERVALO_ENTRE_PAGINAS,
    PASTA_BRONZE,
    ARQUIVO_LOG
)


# ==================================================
# 1. CONFIGURAÇÃO DOS LOGS
# ==================================================

pasta_logs = Path(ARQUIVO_LOG).parent
pasta_logs.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            ARQUIVO_LOG,
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# ==================================================
# 2. FUNÇÃO DE REQUISIÇÃO COM NOVAS TENTATIVAS
# ==================================================

def consultar_api(parametros, pagina):

    for tentativa in range(1, MAX_TENTATIVAS + 1):

        try:
            logger.info(
                "Consultando página %s (tentativa %s/%s)",
                pagina,
                tentativa,
                MAX_TENTATIVAS
            )

            resposta = requests.get(
                URL,
                params=parametros,
                timeout=TIMEOUT
            )

            resposta.raise_for_status()

            dados = resposta.json()

            if not isinstance(dados.get("resultado"), list):
                raise ValueError(
                    "A resposta da API não contém uma lista válida em 'resultado'."
                )

            return dados

        except requests.HTTPError as erro:

            status = erro.response.status_code

            if 400 <= status < 500 and status != 429:
                logger.error(
                    "Erro HTTP não recuperável na página %s: %s",
                    pagina,
                    status
                )
                raise

            logger.warning(
                "Erro HTTP temporário na página %s: %s",
                pagina,
                status
            )

        except (requests.RequestException, ValueError) as erro:

            logger.warning(
                "Falha na página %s: %s",
                pagina,
                erro
            )

        if tentativa < MAX_TENTATIVAS:
            espera = 2 ** tentativa

            logger.info(
                "Nova tentativa em %s segundos...",
                espera
            )

            time.sleep(espera)

    raise RuntimeError(
        f"Não foi possível consultar a página {pagina} "
        f"após {MAX_TENTATIVAS} tentativas."
    )


# ==================================================
# 3. EXTRAÇÃO DOS DADOS
# ==================================================

def extrair_dados():

    todos_registros = []

    inicio_extracao = datetime.now()
    logger.info("Iniciando extração de dados.")

    dados = consultar_api(PARAMETROS, pagina=1)

    total_registros_api = dados.get("totalRegistros", 0)
    total_paginas_api = dados.get("totalPaginas", 1)

    logger.info(
        "Total informado pela API: %s registros e %s páginas.",
        total_registros_api,
        total_paginas_api
    )

    paginas_extrair = min(
        total_paginas_api,
        LIMITE_PAGINAS
    )

    logger.info(
        "Quantidade de páginas desta execução: %s",
        paginas_extrair
    )

    registros = dados["resultado"]
    todos_registros.extend(registros)

    logger.info(
        "Página 1 concluída: %s registros.",
        len(registros)
    )

    for pagina in range(2, paginas_extrair + 1):

        parametros_pagina = PARAMETROS.copy()
        parametros_pagina["pagina"] = pagina

        dados_pagina = consultar_api(
            parametros_pagina,
            pagina
        )

        registros = dados_pagina["resultado"]
        todos_registros.extend(registros)

        logger.info(
            "Página %s concluída: %s registros.",
            pagina,
            len(registros)
        )

        time.sleep(INTERVALO_ENTRE_PAGINAS)

    fim_extracao = datetime.now()

    metadados = {
        "fonte": "Compras.gov.br - Dados Abertos",
        "endpoint": URL,
        "data_inicio_extracao": inicio_extracao.isoformat(),
        "data_fim_extracao": fim_extracao.isoformat(),
        "parametros": PARAMETROS,
        "total_registros_api": total_registros_api,
        "total_paginas_api": total_paginas_api,
        "paginas_extraidas": paginas_extrair,
        "total_registros_extraidos": len(todos_registros)
    }

    logger.info(
        "Extração finalizada. Total de registros: %s",
        len(todos_registros)
    )

    return todos_registros, metadados

# ==================================================
# 4. SALVAR DADOS BRUTOS
# ==================================================

def salvar_bronze(registros, metadados):

    agora = datetime.now()

    identificador_execucao = (
        f"execucao_{agora.strftime('%Y%m%d_%H%M%S')}_"
        f"{uuid.uuid4().hex[:8]}"
    )

    pasta_saida = (
        Path(PASTA_BRONZE)
        / f"ano={agora.year}"
        / f"mes={agora.month:02d}"
        / f"dia={agora.day:02d}"
        / identificador_execucao
    )

    pasta_saida.mkdir(parents=True, exist_ok=True)

    arquivo_dados = pasta_saida / "dados.json"
    arquivo_metadados = pasta_saida / "metadados.json"

    dados_extraidos = {
        "resultado": registros
    }

    with arquivo_dados.open("w", encoding="utf-8") as arquivo:
        json.dump(
            dados_extraidos,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    metadados["id_execucao"] = identificador_execucao

    with arquivo_metadados.open("w", encoding="utf-8") as arquivo:
        json.dump(
            metadados,
            arquivo,
            ensure_ascii=False,
            indent=4
        )

    logger.info("Dados Bronze salvos em: %s", arquivo_dados)
    logger.info("Metadados salvos em: %s", arquivo_metadados)

    return pasta_saida

# ==================================================
# 5. EXECUÇÃO PRINCIPAL
# ==================================================

def executar_extracao():

    try:
        registros, metadados = extrair_dados()

        pasta_saida = salvar_bronze(
            registros,
            metadados
        )

        logger.info(
            "Processo de extração concluído com sucesso. Pasta: %s",
            pasta_saida
        )
        
        return pasta_saida

    except Exception:
        logger.exception("A extração foi interrompida.")
        raise


if __name__ == "__main__":
    executar_extracao()
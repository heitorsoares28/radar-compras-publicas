# ==================================================
# CONFIGURAÇÕES DA API
# ==================================================

URL = (
    "https://dadosabertos.compras.gov.br/"
    "modulo-contratacoes/"
    "1_consultarContratacoes_PNCP_14133"
)

PARAMETROS = {
    "pagina": 1,
    "tamanhoPagina": 10,
    "dataPublicacaoPncpInicial": "2026-11-01",
    "dataPublicacaoPncpFinal": "2026-11-07",
    "codigoModalidade": 6,
}


# ==================================================
# CONFIGURAÇÕES DA EXTRAÇÃO
# ==================================================

LIMITE_PAGINAS = 3

MAX_TENTATIVAS = 3

TIMEOUT = 30

INTERVALO_ENTRE_PAGINAS = 0.2


# ==================================================
# CONFIGURAÇÕES DE ARQUIVOS
# ==================================================

PASTA_BRONZE = "data/bronze/contratacoes"

ARQUIVO_JSON = "data/raw/contratacoes_teste.json"

ARQUIVO_LOG = "logs/extracao.log"

# ==================================================
# CONFIGURAÇÕES DO GOOGLE CLOUD STORAGE
# ==================================================

BUCKET_GCS = "radar-compras-publicas-heitor-2026"
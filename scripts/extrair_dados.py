
from pathlib import Path
import json
import requests
import time

url = (
    "https://dadosabertos.compras.gov.br/"
    "modulo-contratacoes/"
    "1_consultarContratacoes_PNCP_14133"
)

params = {
    "pagina": 1,
    "tamanhoPagina": 10,
    "dataPublicacaoPncpInicial": "2026-11-01",
    "dataPublicacaoPncpFinal": "2026-11-07",
    "codigoModalidade": 6,
}

# Limite de páginas para esta execução
limite_paginas = 3

todos_registros = []

print("Consultando primeira página...")

resposta = requests.get(
    url,
    params=params,
    timeout=30
)

resposta.raise_for_status()
dados = resposta.json()

# Metadados retornados pela API
total_registros_api = dados.get("totalRegistros", 0)
total_paginas_api = dados.get("totalPaginas", 1)

print("Total de registros informado pela API:", total_registros_api)
print("Total de páginas informado pela API:", total_paginas_api)

# Definir quantas páginas serão extraídas nesta execução
paginas_extrair = min(
    total_paginas_api,
    limite_paginas
)

print("Páginas que serão extraídas:", paginas_extrair)

# Extrair registros da primeira página
todos_registros.extend(dados["resultado"])

print("Página 1:", len(dados["resultado"]), "registros")

# Consultar as páginas restantes
for pagina in range(2, paginas_extrair + 1):

    print(f"\nConsultando página {pagina}...")

    params_pagina = params.copy()
    params_pagina["pagina"] = pagina

    resposta = requests.get(
        url,
        params=params_pagina,
        timeout=30
    )

    resposta.raise_for_status()
    dados_pagina = resposta.json()

    registros = dados_pagina["resultado"]
    todos_registros.extend(registros)

    print("Registros recebidos:", len(registros))

    time.sleep(0.2)

# Montar JSON consolidado
dados_extraidos = {
    "resultado": todos_registros
}

# Criar pasta de saída
pasta_saida = Path("data/raw")
pasta_saida.mkdir(parents=True, exist_ok=True)

arquivo_json = pasta_saida / "contratacoes_teste.json"

# Salvar JSON bruto
with arquivo_json.open("w", encoding="utf-8") as arquivo:
    json.dump(
        dados_extraidos,
        arquivo,
        ensure_ascii=False,
        indent=4
    )

print("\n--- Extração concluída ---")
print("Total extraído:", len(todos_registros))
print("Arquivo salvo em:", arquivo_json)

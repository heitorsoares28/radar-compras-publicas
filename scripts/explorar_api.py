
from pathlib import Path
import requests
import json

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

# Quantas páginas queremos testar
quantidade_paginas = 3

# Lista para armazenar os registros de todas as páginas
todos_registros = []

try:
    for pagina in range(1, quantidade_paginas + 1):

        print(f"\nConsultando página {pagina}...")

        # Copiar os parâmetros originais
        params_pagina = params.copy()

        # Alterar somente o número da página
        params_pagina["pagina"] = pagina

        response = requests.get(
            url,
            params=params_pagina,
            timeout=30
        )

        response.raise_for_status()

        dados = response.json()

        # Extrair os registros da página
        registros = dados["resultado"]

        # Adicionar os registros à lista geral
        todos_registros.extend(registros)

        print("Registros recebidos:", len(registros))

    # Criar pasta para armazenar os dados
    pasta_dados = Path("data/samples")
    pasta_dados.mkdir(parents=True, exist_ok=True)

    # Organizar o resultado final
    dados_combinados = {
        "quantidade_paginas_consultadas": quantidade_paginas,
        "total_registros_extraidos": len(todos_registros),
        "resultado": todos_registros
    }

    # Salvar todas as páginas em um único JSON
    arquivo_json = pasta_dados / "contratacoes_3_paginas.json"

    with arquivo_json.open("w", encoding="utf-8") as arquivo:
        json.dump(
            dados_combinados,
            arquivo,
            ensure_ascii=False,
            indent=2
        )

    print("\nExtração concluída!")
    print("Total de registros:", len(todos_registros))
    print("Arquivo salvo em:", arquivo_json)

except requests.exceptions.RequestException as erro:
    print("Erro na requisição:", erro)

except (ValueError, KeyError) as erro:
    print("Erro ao interpretar a resposta:", erro)
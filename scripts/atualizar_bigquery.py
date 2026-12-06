
from google.cloud import bigquery

from config import BUCKET_GCS


PROJECT_ID = "radar-compras-publicas"
LOCALIZACAO = "southamerica-east1"


def atualizar_tabela_externa(cliente, dataset_id, tabela_id, uri):
    """
    Atualiza o caminho GCS de uma tabela externa do BigQuery.
    """

    identificador_tabela = f"{PROJECT_ID}.{dataset_id}.{tabela_id}"

    tabela = cliente.get_table(identificador_tabela)

    configuracao_externa = bigquery.ExternalConfig("PARQUET")
    configuracao_externa.source_uris = [uri]

    tabela.external_data_configuration = configuracao_externa

    cliente.update_table(
        tabela,
        ["external_data_configuration"]
    )

    print(f"Tabela atualizada: {identificador_tabela}")
    print(f"Origem: {uri}")


def executar_atualizacao_bigquery(id_execucao):
    """
    Atualiza as quatro tabelas externas para a execução mais recente.
    """

    print("\n" + "=" * 50)
    print("ATUALIZAÇÃO DAS TABELAS EXTERNAS DO BIGQUERY")
    print("=" * 50)

    cliente = bigquery.Client(
        project=PROJECT_ID,
        location=LOCALIZACAO
    )

    tabelas = {
        "silver": {
            "contratacoes": (
                f"silver/contratacoes/{id_execucao}/contratacoes.parquet"
            )
        },
        "gold": {
            "contratacoes_por_uf": (
                f"gold/contratacoes/{id_execucao}/contratacoes_por_uf.parquet"
            ),
            "contratacoes_por_modalidade": (
                f"gold/contratacoes/{id_execucao}/contratacoes_por_modalidade.parquet"
            ),
            "contratacoes_por_periodo": (
                f"gold/contratacoes/{id_execucao}/contratacoes_por_periodo.parquet"
            )
        }
    }

    for dataset_id, tabelas_dataset in tabelas.items():
        for tabela_id, caminho in tabelas_dataset.items():

            uri = f"gs://{BUCKET_GCS}/{caminho}"

            atualizar_tabela_externa(
                cliente,
                dataset_id,
                tabela_id,
                uri
            )

    print("\nTodas as tabelas externas foram atualizadas!")

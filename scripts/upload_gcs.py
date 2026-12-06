from pathlib import Path

from google.cloud import storage

from config import BUCKET_GCS


# ==================================================
# CONFIGURAÇÕES DAS CAMADAS
# ==================================================

PASTA_BRONZE = Path("data/bronze/contratacoes")
PASTA_SILVER = Path("data/silver/contratacoes")
PASTA_GOLD = Path("data/gold/contratacoes")


# ==================================================
# FUNÇÃO DE UPLOAD
# ==================================================

def enviar_pasta(bucket, pasta_local, prefixo_gcs):

    pasta_local = Path(pasta_local)

    if not pasta_local.exists():
        raise FileNotFoundError(
            f"Pasta não encontrada: {pasta_local}"
        )

    arquivos = [
        arquivo
        for arquivo in pasta_local.rglob("*")
        if arquivo.is_file()
    ]

    if not arquivos:
        raise ValueError(
            f"Nenhum arquivo encontrado em: {pasta_local}"
        )

    for arquivo in arquivos:

        caminho_relativo = arquivo.relative_to(pasta_local)

        caminho_gcs = (
            f"{prefixo_gcs}/{caminho_relativo}"
        )

        blob = bucket.blob(caminho_gcs)

        blob.upload_from_filename(
            str(arquivo)
        )

        print(
            f"Arquivo enviado: {caminho_gcs}"
        )

    print(
        f"Upload concluído: {len(arquivos)} arquivo(s)."
    )


# ==================================================
# UPLOAD DAS CAMADAS
# ==================================================

def executar_upload(pasta_bronze, id_execucao):

    print("\n" + "=" * 50)
    print("UPLOAD DAS CAMADAS PARA O GCS")
    print("=" * 50)

    cliente = storage.Client()

    bucket = cliente.bucket(BUCKET_GCS)

    # BRONZE
    pasta_bronze = Path(pasta_bronze)

    caminho_relativo_bronze = (
        pasta_bronze.relative_to(PASTA_BRONZE)
    )

    prefixo_bronze = (
        f"bronze/contratacoes/"
        f"{caminho_relativo_bronze}"
    )

    print("\nEnviando camada Bronze...")

    enviar_pasta(
        bucket,
        pasta_bronze,
        prefixo_bronze
    )

    # SILVER
    pasta_silver = PASTA_SILVER / id_execucao

    print("\nEnviando camada Silver...")

    enviar_pasta(
        bucket,
        pasta_silver,
        f"silver/contratacoes/{id_execucao}"
    )

    # GOLD
    pasta_gold = PASTA_GOLD / id_execucao

    print("\nEnviando camada Gold...")

    enviar_pasta(
        bucket,
        pasta_gold,
        f"gold/contratacoes/{id_execucao}"
    )

    print("\nUpload de todas as camadas concluído!")

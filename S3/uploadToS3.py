from logging import root
from pathlib import Path
import boto3
from botocore.exceptions import BotoCoreError, ClientError

#from web_extractor.core.exceptions import StorageError


def upload_downloaded_file_to_s3(
    downloaded_file: Path,
    *,
    bucket: str,
    prefix: str = "bronze",
    region: str | None = None,
) -> str:
    """Envoie un fichier téléchargé vers Amazon S3 et retourne son URI s3://."""
    file = self.directory(root, source)
    if not file.exists():
        raise Exception(f"Fichier téléchargé introuvable : '{downloaded_file}'.")

    key = f"{prefix.strip('/')}/{file.name}" if prefix.strip("/") else file.name
    client = boto3.client("s3", region_name=region) if region else boto3.client("s3")

    try:
        client.upload_file(
            Filename=str(file),
            Bucket=bucket,
            Key=key,
            ExtraArgs={"ServerSideEncryption": "AES256"},
        )
    except (BotoCoreError, ClientError) as exc:
        raise Exception(f"Échec de l'envoi vers s3://{bucket}/{key} : {exc}") from exc

    return f"s3://{bucket}/{key}"

upload_downloaded_file_to_s3(downloaded_file="data//donnees_quebec//2026-12-19//001728_d3919bcf.csv", bucket="donnees_quebec", prefix="donnees_quebec", region="us-east-1")
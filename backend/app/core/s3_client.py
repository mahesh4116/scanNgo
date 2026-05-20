import boto3
from botocore.exceptions import ClientError
from app.core.config import settings
import uuid
from pathlib import Path

s3_client = boto3.client(
    "s3",
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    region_name=settings.AWS_REGION,
)

BUCKET = settings.AWS_S3_BUCKET
CDN_BASE = f"https://{BUCKET}.s3.{settings.AWS_REGION}.amazonaws.com"


def _make_key(folder: str, ext: str) -> str:
    return f"{folder}/{uuid.uuid4().hex}{ext}"


def upload_file_to_s3(file_bytes: bytes, folder: str, content_type: str, ext: str) -> str:
    """Upload bytes to S3 and return the public CDN URL."""
    key = _make_key(folder, ext)
    s3_client.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=file_bytes,
        ContentType=content_type,
        ACL="public-read",
    )
    return f"{CDN_BASE}/{key}"


def upload_product_image(file_bytes: bytes) -> str:
    return upload_file_to_s3(file_bytes, "products", "image/jpeg", ".jpg")


def upload_profile_image(file_bytes: bytes) -> str:
    return upload_file_to_s3(file_bytes, "profiles", "image/jpeg", ".jpg")


def upload_store_banner(file_bytes: bytes) -> str:
    return upload_file_to_s3(file_bytes, "stores", "image/jpeg", ".jpg")


def upload_receipt_pdf(file_bytes: bytes) -> str:
    return upload_file_to_s3(file_bytes, "receipts", "application/pdf", ".pdf")


def upload_ai_image(file_bytes: bytes) -> str:
    return upload_file_to_s3(file_bytes, "ai-uploads", "image/jpeg", ".jpg")


def delete_from_s3(url: str):
    """Delete a file given its full CDN URL."""
    try:
        key = url.replace(f"{CDN_BASE}/", "")
        s3_client.delete_object(Bucket=BUCKET, Key=key)
    except ClientError:
        pass


def generate_presigned_url(key: str, expiry: int = 3600) -> str:
    """Generate a temporary signed download URL."""
    return s3_client.generate_presigned_url(
        "get_object",
        Params={"Bucket": BUCKET, "Key": key},
        ExpiresIn=expiry,
    )

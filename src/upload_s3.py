"""Optional upload to a bucket you own. No AWS resource is created by this script."""
import os
from pathlib import Path
import boto3

ROOT = Path(__file__).resolve().parents[1]
file_path = ROOT / "data/processed/sales_clean.csv"
bucket = os.environ["S3_BUCKET"]
key = "sales/curated/sales_clean.csv"
s3 = boto3.client("s3", region_name=os.getenv("AWS_REGION", "eu-west-1"))
s3.upload_file(str(file_path), bucket, key)
print(f"Uploaded s3://{bucket}/{key}")

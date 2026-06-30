resource "aws_s3_object" "extract_standardize" {

  bucket = var.bucket_name

  key = "scripts/extract_standardize.py"

  source = "${path.root}/../../glue-scripts/extract_standardize.py"

  etag = filemd5("${path.root}/../../glue-scripts/extract_standardize.py")

}

resource "aws_s3_object" "pii_mask" {

  bucket = var.bucket_name

  key = "scripts/pii_mask.py"

  source = "${path.root}/../../glue-scripts/pii_mask.py"

  etag = filemd5("${path.root}/../../glue-scripts/pii_mask.py")

}

resource "aws_s3_object" "parquet_partition" {

  bucket = var.bucket_name

  key = "scripts/parquet_partition.py"

  source = "${path.root}/../../glue-scripts/parquet_partition.py"

  etag = filemd5("${path.root}/../../glue-scripts/parquet_partition.py")

}
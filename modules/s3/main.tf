resource "aws_s3_bucket" "datalake" {
  bucket = "${var.project_name}-${var.environment}-${var.account_id}"
}



resource "aws_s3_bucket_server_side_encryption_configuration" "this" {
  bucket = aws_s3_bucket.datalake.id

  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = var.kms_key_arn
      sse_algorithm     = "aws:kms"
    }
  }
}



resource "aws_s3_bucket_versioning" "this" {
  bucket = aws_s3_bucket.datalake.id

  versioning_configuration {
    status = "Enabled"
  }
}





resource "aws_s3_bucket_public_access_block" "this" {
  bucket = aws_s3_bucket.datalake.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}



resource "aws_s3_bucket_ownership_controls" "this" {
  bucket = aws_s3_bucket.datalake.id

  rule {
    object_ownership = "BucketOwnerPreferred"
  }
}

#############################################################
# Data Lake Folder Structure
#############################################################

resource "aws_s3_object" "folders" {

  for_each = toset([
    "raw/",
    "processed/",
    "curated/",
    "curated/pii/",
    "curated/parquet/",
    "scripts/",
    "athena-results/"
  ])

  bucket  = aws_s3_bucket.datalake.id
  key     = each.value
  content = ""

}


#############################################################
# Upload Glue Scripts
#############################################################

resource "aws_s3_object" "glue_scripts" {

  for_each = {
    extract = "${path.root}/../../scripts/extract_standardize.py"
    pii     = "${path.root}/../../scripts/pii_mask.py"
    parquet = "${path.root}/../../scripts/parquet_partition.py"
  }

  bucket = aws_s3_bucket.datalake.id

  key = "scripts/${basename(each.value)}"

  source = each.value

  etag = filemd5(each.value)

}
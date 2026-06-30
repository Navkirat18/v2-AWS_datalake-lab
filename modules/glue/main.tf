resource "aws_cloudwatch_log_group" "glue" {
  name              = "/aws-glue/${var.project_name}-${var.environment}"
  retention_in_days = 30


}

resource "aws_glue_catalog_database" "this" {
  name = "${var.project_name}_${var.environment}_db"
}

resource "aws_glue_security_configuration" "this" {
  name = "${var.project_name}-${var.environment}-security"

  encryption_configuration {

    cloudwatch_encryption {
      cloudwatch_encryption_mode = "DISABLED"
    }
    job_bookmarks_encryption {
      job_bookmarks_encryption_mode = "CSE-KMS"
      kms_key_arn                   = var.kms_key_arn
    }

    s3_encryption {
      s3_encryption_mode = "SSE-KMS"
      kms_key_arn        = var.kms_key_arn
    }
  }
}


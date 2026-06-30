resource "aws_kms_key" "this" {
  description             = "KMS key for Data Lake"
  deletion_window_in_days = 7

  enable_key_rotation = true
}

resource "aws_kms_alias" "this" {
  name = "alias/${var.project_name}-${var.environment}-key-v2"

  target_key_id = aws_kms_key.this.key_id
}


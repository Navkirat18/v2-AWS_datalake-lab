resource "aws_glue_job" "extract_standardize" {
  name     = "${var.project_name}-${var.environment}-extract-standardize"
  role_arn = var.glue_role_arn

  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  timeout           = 60

  security_configuration = var.glue_security_configuration

  command {
    name            = "glueetl"
    script_location = "s3://${var.bucket_name}/scripts/extract_standardize.py"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language" = "python"

    "--bucket_name" = var.bucket_name

    "--raw_path"       = "raw/"
    "--processed_path" = "processed/"

    "--additional-python-modules" = "openpyxl==3.1.2,pyarrow==14.0.2"
  }
}

resource "aws_glue_job" "pii_mask" {
  name     = "${var.project_name}-${var.environment}-pii-mask"
  role_arn = var.glue_role_arn

  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  timeout           = 60

  security_configuration = var.glue_security_configuration

  command {
    name            = "glueetl"
    script_location = "s3://${var.bucket_name}/scripts/pii_mask.py"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language" = "python"

    "--bucket_name" = var.bucket_name

    "--processed_path" = "processed/"
    "--curated_path"   = "curated/pii/"

    "--additional-python-modules" = "openpyxl==3.1.2,pyarrow==14.0.2"
  }
}

resource "aws_glue_job" "parquet_partition" {
  name     = "${var.project_name}-${var.environment}-parquet-partition"
  role_arn = var.glue_role_arn

  glue_version      = "4.0"
  worker_type       = "G.1X"
  number_of_workers = 2
  timeout           = 60

  security_configuration = var.glue_security_configuration

  command {
    name            = "glueetl"
    script_location = "s3://${var.bucket_name}/scripts/parquet_partition.py"
    python_version  = "3"
  }

  default_arguments = {
    "--job-language" = "python"

    "--bucket_name" = var.bucket_name

    "--source_path" = "curated/pii/"
    "--target_path" = "curated/parquet/"

    "--additional-python-modules" = "openpyxl==3.1.2,pyarrow==14.0.2"
  }
}

resource "aws_glue_workflow" "this" {
  name = "${var.project_name}-${var.environment}-workflow"
}


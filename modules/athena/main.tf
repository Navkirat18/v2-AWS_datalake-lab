resource "aws_athena_workgroup" "this" {

  name = "${var.project_name}-${var.environment}-workgroup"

  force_destroy = true

  configuration {

    enforce_workgroup_configuration = true

    result_configuration {

      output_location = "s3://${var.bucket_name}/athena-results/"
    }
  }
}
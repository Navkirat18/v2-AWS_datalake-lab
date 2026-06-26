resource "aws_glue_crawler" "curated" {

  name          = "${var.project_name}-${var.environment}-curated-crawler"
  database_name = var.database_name
  role          = var.glue_role_arn

  s3_target {
    path = "s3://${var.bucket_name}/curated/parquet/"
  }

  schema_change_policy {
    delete_behavior = "LOG"
    update_behavior = "UPDATE_IN_DATABASE"
  }

  configuration = jsonencode({
    Version = 1.0


    CrawlerOutput = {
      Partitions = {
        AddOrUpdateBehavior = "InheritFromTable"
      }
    }
  })
}
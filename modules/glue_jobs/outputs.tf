output "extract_job_name" {
  value = aws_glue_job.extract_standardize.name
}

output "pii_job_name" {
  value = aws_glue_job.pii_mask.name
}

output "parquet_job_name" {
  value = aws_glue_job.parquet_partition.name
}

output "workflow_name" {
  value = aws_glue_workflow.this.name
}
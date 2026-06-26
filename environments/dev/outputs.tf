output "bucket_name" {
  value = module.s3.bucket_name
}

output "bucket_arn" {
  value = module.s3.bucket_arn
}

output "kms_key_arn" {
  value = module.kms.kms_key_arn
}

output "glue_role_arn" {
  value = module.iam.glue_role_arn
}


output "glue_database_name" {
  value = module.glue.database_name
}

output "glue_security_configuration" {
  value = module.glue.security_configuration_name
}


output "workflow_name" {
  value = module.glue_jobs.workflow_name
}

output "extract_job_name" {
  value = module.glue_jobs.extract_job_name
}

output "pii_job_name" {
  value = module.glue_jobs.pii_job_name
}

output "parquet_job_name" {
  value = module.glue_jobs.parquet_job_name
}

output "athena_workgroup" {
  value = module.athena.workgroup_name
}

output "event_rule_name" {
  value = module.eventbridge.event_rule_name
}

output "start_trigger" {
  value = module.glue_triggers.start_trigger
}

output "pii_trigger" {
  value = module.glue_triggers.pii_trigger
}

output "parquet_trigger" {
  value = module.glue_triggers.parquet_trigger
}


output "crawler_name" {
  value = module.glue_crawler.crawler_name
}
output "eventbridge_role_arn" {
  value = module.eventbridge.eventbridge_role_arn
}

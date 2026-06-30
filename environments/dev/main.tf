module "kms" {
  source = "../../modules/kms"

  project_name = var.project_name
  environment  = var.environment
}

module "s3" {
  source = "../../modules/s3"

  project_name = var.project_name
  environment  = var.environment
  account_id   = var.account_id

  kms_key_arn = module.kms.kms_key_arn
}


module "iam" {

  source = "../../modules/iam"

  project_name = var.project_name
  environment  = var.environment

  bucket_arn  = module.s3.bucket_arn
  kms_key_arn = module.kms.kms_key_arn

  admin_users    = var.admin_users
  readonly_users = var.readonly_users

}



module "glue" {
  source = "../../modules/glue"

  project_name = var.project_name
  environment  = var.environment

  bucket_name   = module.s3.bucket_name
  kms_key_arn   = module.kms.kms_key_arn
  glue_role_arn = module.iam.glue_role_arn
}

module "glue_jobs" {
  source = "../../modules/glue_jobs"

  project_name = var.project_name
  environment  = var.environment

  bucket_name                 = module.s3.bucket_name
  glue_role_arn               = module.iam.glue_role_arn
  glue_security_configuration = module.glue.security_configuration_name
}

module "athena" {

  source = "../../modules/athena"

  project_name = var.project_name
  environment  = var.environment

  bucket_name = module.s3.bucket_name
}

module "eventbridge" {

  source = "../../modules/eventbridge"

  project_name = var.project_name
  environment  = var.environment

  workflow_name = module.glue_jobs.workflow_name

  bucket_name = module.s3.bucket_name
}

module "glue_crawler" {

  source = "../../modules/glue_crawler"

  project_name = var.project_name
  environment  = var.environment

  bucket_name   = module.s3.bucket_name
  database_name = module.glue.database_name
  glue_role_arn = module.iam.glue_role_arn

}


module "glue_triggers" {

  source = "../../modules/glue_triggers"

  project_name = var.project_name
  environment  = var.environment

  workflow_name = module.glue_jobs.workflow_name

  extract_job_name = module.glue_jobs.extract_job_name
  pii_job_name     = module.glue_jobs.pii_job_name
  parquet_job_name = module.glue_jobs.parquet_job_name

  crawler_name = module.glue_crawler.crawler_name

  depends_on = [
    module.glue_jobs,
    module.glue_crawler
  ]
}
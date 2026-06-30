variable "environment" {
  default = "dev"
}

variable "project_name" {
  default = "datalake"
}

variable "aws_region" {
  default = "ap-south-1"
}


variable "account_id" {
  description = "AWS Account ID"
  type        = string
}

variable "admin_users" {
  description = "Admin IAM Users"
  type        = list(string)
  default     = []
}

variable "readonly_users" {
  description = "Curated ReadOnly IAM Users"
  type        = list(string)
  default     = []
}
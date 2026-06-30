variable "project_name" {
  type = string
}

variable "environment" {
  type = string
}

variable "bucket_arn" {
  type = string
}

variable "kms_key_arn" {
  type = string
}

variable "admin_users" {
  description = "Admin Users"
  type        = list(string)
  default     = []
}

variable "readonly_users" {
  description = "Curated ReadOnly Users"
  type        = list(string)
  default     = []
}
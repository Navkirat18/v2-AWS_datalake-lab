output "database_name" {
  value = aws_glue_catalog_database.this.name
}

output "security_configuration_name" {
  value = aws_glue_security_configuration.this.name
}



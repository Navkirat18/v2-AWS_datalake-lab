output "start_trigger" {
  value = aws_glue_trigger.start_trigger.name
}

output "pii_trigger" {
  value = aws_glue_trigger.pii_trigger.name
}

output "parquet_trigger" {
  value = aws_glue_trigger.parquet_trigger.name
}
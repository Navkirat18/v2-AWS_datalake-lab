output "glue_role_arn" {
  value = aws_iam_role.glue_role.arn
}

output "admin_group" {
  value = aws_iam_group.admin_group.name
}

output "readonly_group" {
  value = aws_iam_group.readonly_group.name
}
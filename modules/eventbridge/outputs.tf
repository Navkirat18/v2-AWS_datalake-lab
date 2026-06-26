output "event_rule_name" {
  value = aws_cloudwatch_event_rule.glue_schedule.name
}

output "eventbridge_role_arn" {
  value = aws_iam_role.eventbridge_role.arn
}

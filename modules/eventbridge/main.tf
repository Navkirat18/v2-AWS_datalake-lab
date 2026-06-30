resource "aws_cloudwatch_event_rule" "glue_schedule" {

  name = "${var.project_name}-${var.environment}-glue-schedule"

  # 6:00 AM, 1:00 PM, 6:00 PM UTC
  schedule_expression = "cron(30 0,7,12 * * ? *)"
}

data "aws_caller_identity" "current" {}

data "aws_region" "current" {}

resource "aws_iam_role" "eventbridge_role" {

  name = "${var.project_name}-${var.environment}-eventbridge-role"

  assume_role_policy = jsonencode({

    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "events.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_role_policy" "eventbridge_policy" {

  name = "${var.project_name}-${var.environment}-eventbridge-policy"

  role = aws_iam_role.eventbridge_role.id

  policy = jsonencode({

    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Action = [
          "glue:StartWorkflowRun"
        ]

        Resource = "*"
      }
    ]
  })
}

resource "aws_cloudwatch_event_target" "glue_workflow" {

  rule = aws_cloudwatch_event_rule.glue_schedule.name

  arn = "arn:aws:glue:${data.aws_region.current.region}:${data.aws_caller_identity.current.account_id}:workflow/${var.workflow_name}"

  role_arn = aws_iam_role.eventbridge_role.arn
}
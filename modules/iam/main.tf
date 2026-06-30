data "aws_iam_policy_document" "glue_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["glue.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "glue_role" {
  name = "${var.project_name}-${var.environment}-glue-role"

  assume_role_policy = data.aws_iam_policy_document.glue_assume_role.json
}

resource "aws_iam_role_policy" "glue_policy" {
  name = "${var.project_name}-${var.environment}-glue-policy"

  role = aws_iam_role.glue_role.id

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [

      {
        Sid    = "S3Access"
        Effect = "Allow"

        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket"
        ]

        Resource = [
          var.bucket_arn,
          "${var.bucket_arn}/*"
        ]
      },

      {
        Sid    = "KMSAccess"
        Effect = "Allow"

        Action = [
          "kms:Decrypt",
          "kms:Encrypt",
          "kms:GenerateDataKey",
          "kms:DescribeKey"
        ]

        Resource = [
          var.kms_key_arn
        ]
      },

      {
        Sid    = "CloudWatchLogs"
        Effect = "Allow"

        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:AssociateKmsKey"
        ]

        Resource = "*"
      },

      {
        Sid    = "GlueAccess"
        Effect = "Allow"

        Action = [
          "glue:*"
        ]

        Resource = "*"
      }
    ]
  })
}


#############################################################
# IAM USERS
#############################################################

resource "aws_iam_user" "users" {

  for_each = toset(
    concat(
      var.admin_users,
      var.readonly_users
    )
  )

  name = each.value
}

#############################################################
# IAM GROUPS
#############################################################

resource "aws_iam_group" "admin_group" {

  name = "${var.project_name}-${var.environment}-admins"

}

resource "aws_iam_group" "readonly_group" {

  name = "${var.project_name}-${var.environment}-curated-readonly"

}

#############################################################
# ADMIN POLICY
#############################################################

resource "aws_iam_policy" "admin_policy" {

  name = "${var.project_name}-${var.environment}-admin-policy"

  policy = jsonencode({

    Version = "2012-10-17"

    Statement = [

      {

        Effect = "Allow"

        Action = "*"

        Resource = "*"

      }

    ]

  })

}

#############################################################
# ATTACH ADMIN POLICY
#############################################################

resource "aws_iam_group_policy_attachment" "admin_attach" {

  group = aws_iam_group.admin_group.name

  policy_arn = aws_iam_policy.admin_policy.arn

}

#############################################################
# READ ONLY POLICY
#############################################################

resource "aws_iam_policy" "readonly_policy" {

  name = "${var.project_name}-${var.environment}-curated-readonly-policy"

  policy = jsonencode({

    Version = "2012-10-17"

    Statement = [

      {

        Sid = "BucketList"

        Effect = "Allow"

        Action = [

          "s3:ListBucket"

        ]

        Resource = [

          var.bucket_arn

        ]

        Condition = {

          StringLike = {

            "s3:prefix" = [

              "curated/*",

              "curated"

            ]

          }

        }

      },

      {

        Sid = "CuratedObjects"

        Effect = "Allow"

        Action = [

          "s3:GetObject"

        ]

        Resource = [

          "${var.bucket_arn}/curated/*"

        ]

      }

    ]

  })

}

#############################################################
# ATTACH READONLY POLICY
#############################################################

resource "aws_iam_group_policy_attachment" "readonly_attach" {

  group = aws_iam_group.readonly_group.name

  policy_arn = aws_iam_policy.readonly_policy.arn

}

#############################################################
# ADMIN MEMBERSHIP
#############################################################

resource "aws_iam_user_group_membership" "admins" {

  for_each = toset(var.admin_users)

  user = aws_iam_user.users[each.value].name

  groups = [

    aws_iam_group.admin_group.name

  ]

}

#############################################################
# READONLY MEMBERSHIP
#############################################################

resource "aws_iam_user_group_membership" "readonly" {

  for_each = toset(var.readonly_users)

  user = aws_iam_user.users[each.value].name

  groups = [

    aws_iam_group.readonly_group.name

  ]

}
data "aws_caller_identity" "current" {}

resource "aws_kms_key" "evidence_kms" {
  description             = "KMS Key for DFIR Memory Dumps & Forensic Evidence Encryption"
  deletion_window_in_days = 30
  enable_key_rotation     = true
  policy                  = data.aws_iam_policy_document.kms_evidence_policy.json
}

resource "aws_kms_alias" "evidence_kms_alias" {
  name          = "alias/${var.prefix}-evidence-kms"
  target_key_id = aws_kms_key.evidence_kms.key_id
}

data "aws_iam_policy_document" "kms_evidence_policy" {
  statement {
    sid    = "EnableRootOwnerAccess"
    effect = "Allow"

    principals {
      type        = "AWS"
      identifiers = ["arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"]
    }

    actions   = ["kms:*"]
    resources = ["*"]
  }

  statement {
    sid    = "AllowForensicWorkerKMS"
    effect = "Allow"

    principals {
      type        = "Service"
      identifiers = ["ecs-tasks.amazonaws.com", "lambda.amazonaws.com"]
    }

    actions = [
      "kms:Decrypt",
      "kms:GenerateDataKey*",
      "kms:DescribeKey",
    ]
    resources = ["*"]
  }
}

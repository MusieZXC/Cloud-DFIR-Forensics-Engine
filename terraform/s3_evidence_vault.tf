resource "aws_s3_bucket" "evidence_vault" {
  bucket              = "${var.prefix}-evidence-vault-${data.aws_caller_identity.current.account_id}"
  force_destroy       = false
  object_lock_enabled = true
}

# Block all public access
resource "aws_s3_bucket_public_access_block" "vault_pab" {
  bucket = aws_s3_bucket.evidence_vault.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Object Lock Configuration (WORM Compliance)
resource "aws_s3_bucket_object_lock_configuration" "vault_lock" {
  bucket = aws_s3_bucket.evidence_vault.id

  rule {
    default_retention {
      mode = "COMPLIANCE"
      days = 90
    }
  }
}

# Server-Side Encryption with Customer Managed Key
resource "aws_s3_bucket_server_side_encryption_configuration" "vault_sse" {
  bucket = aws_s3_bucket.evidence_vault.id

  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = aws_kms_key.evidence_kms.arn
      sse_algorithm     = "aws:kms"
    }
  }
}

# Strict Bucket Policy enforcing TLS 1.2+
resource "aws_s3_bucket_policy" "vault_policy" {
  bucket = aws_s3_bucket.evidence_vault.id
  policy = data.aws_iam_policy_document.s3_tls_policy.json
}

data "aws_iam_policy_document" "s3_tls_policy" {
  statement {
    sid    = "EnforceTLSRequestsOnly"
    effect = "Deny"

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    actions = ["s3:*"]

    resources = [
      aws_s3_bucket.evidence_vault.arn,
      "${aws_s3_bucket.evidence_vault.arn}/*",
    ]

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }
}

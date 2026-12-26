# =========================================================================
# PROJECT 2: MULTI-CLOUD DFIR & MEMORY FORENSICS AUTOMATION ENGINE
# INFRASTRUCTURE OUTPUTS
# =========================================================================

output "evidence_vault_bucket_name" {
  value       = aws_s3_bucket.evidence_vault.id
  description = "Name of the immutable S3 evidence vault bucket (WORM Object Lock enabled)"
}

output "evidence_vault_bucket_arn" {
  value       = aws_s3_bucket.evidence_vault.arn
  description = "ARN of the immutable S3 evidence vault bucket"
}

output "kms_key_arn" {
  value       = aws_kms_key.evidence_kms.arn
  description = "ARN of the Customer-Managed KMS Key used for forensic evidence encryption"
}

output "kms_key_alias" {
  value       = aws_kms_alias.evidence_kms_alias.name
  description = "Alias of the KMS key used for forensic evidence encryption"
}

output "ram_acquisition_ssm_document_name" {
  value       = aws_ssm_document.ram_acquisition_doc.name
  description = "Name of the AWS Systems Manager Document used for remote AVML RAM capture"
}

output "object_lock_retention_days" {
  value       = 90
  description = "Number of days volatile memory dumps are locked under Compliance Mode WORM retention"
}

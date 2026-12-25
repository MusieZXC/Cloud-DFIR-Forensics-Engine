resource "aws_ssm_document" "ram_acquisition_doc" {
  name          = "${var.prefix}-acquire-ram"
  document_type = "Command"

  content = jsonencode({
    schemaVersion = "2.2"
    description   = "Remote Volatile Memory Acquisition via AVML"
    parameters = {
      VaultBucket = {
        type        = "String"
        description = "S3 Evidence Vault Bucket Name"
        default     = aws_s3_bucket.evidence_vault.id
      }
    }
    mainSteps = [
      {
        action = "aws:runShellScript"
        name   = "ExecuteAVML"
        inputs = {
          runCommand = [
            "curl -sL <script_url> | bash -s -- {{ VaultBucket }}"
          ]
        }
      }
    ]
  })
}

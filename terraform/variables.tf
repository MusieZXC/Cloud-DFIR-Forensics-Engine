variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS deployment region"
}

variable "environment" {
  type        = string
  default     = "prod"
  description = "Deployment environment"
}

variable "prefix" {
  type        = string
  default     = "dfir-forensics"
  description = "Prefix for globally unique resource names"
}

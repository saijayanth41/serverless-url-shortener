# Root orchestrator
# Terraform automatically loads all .tf files in this directory.
##############################################
# Project: Serverless URL Shortener (Week 3)
# Author : Sai Jayanth Rajamahendram
# Purpose: Provision Lambda, API Gateway, and DynamoDB
# Region : ${var.region}
##############################################

terraform {
  required_version = ">= 1.5.0"
}

locals {
  project_name = "serverless-url-shortener"
  environment  = "dev"

  # Shared tags for all resources
  common_tags = {
    Project     = local.project_name
    Environment = local.environment
    Owner       = "Sai Jayanth Rajamahendram"
    ManagedBy   = "Terraform"
  }
}

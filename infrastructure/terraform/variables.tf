variable "resource_group_name" {
  default = "ai-knowledge-hub"
  type    = string
}

variable "location" {
  default = "eastus"
  type    = string
}

variable "environment" {
  default = "production"
  type    = string
}

variable "acr_name" {
  default = "aiknowledgeacr"
  type    = string
}

variable "storage_account_name" {
  default = "aiknowledgestorage"
  type    = string
}

variable "postgres_server_name" {
  default = "ai-knowledge-db"
  type    = string
}

variable "postgres_admin_username" {
  type      = string
  sensitive = true
}

variable "postgres_admin_password" {
  type      = string
  sensitive = true
}

variable "app_service_plan_name" {
  default = "ai-knowledge-plan"
  type    = string
}

variable "app_service_name" {
  default = "ai-knowledge-app"
  type    = string
}

variable "appinsights_name" {
  default = "ai-knowledge-insights"
  type    = string
}
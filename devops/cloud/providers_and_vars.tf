terraform {
  required_version = ">= 1.5.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
  backend "gcs" {}
}

variable "project_id" {
  type = string
}

variable "region" {
  type    = string
  default = "europe-west6"
}

variable "resource_prefix" {
  type    = string
  default = ""
}

locals {
  prefix = var.resource_prefix != "" ? var.resource_prefix : var.project_id
  db_name = var.resource_prefix != "" ? var.resource_prefix : "(default)"
}

provider "google" {
  project = var.project_id
  region  = var.region
}
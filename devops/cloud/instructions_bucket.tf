resource "google_storage_bucket" "instructions" {
  name                        = "${local.prefix}-instructions"
  location                    = var.region
  uniform_bucket_level_access = true
  force_destroy               = true
}

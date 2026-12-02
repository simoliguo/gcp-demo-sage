resource "google_storage_bucket" "instructions" {
  name                        = "${local.prefix}-instructions"
  location                    = var.region
  uniform_bucket_level_access = true
  force_destroy               = true
}

resource "google_storage_bucket_iam_member" "sage_reads_instructions" {
  bucket = google_storage_bucket.instructions.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${local.prefix}-sage-run@${var.project_id}.iam.gserviceaccount.com"
}
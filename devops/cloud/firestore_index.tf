resource "google_firestore_index" "chunks_gcp_embedding" {
  project     = var.project_id
  database    = local.db_name
  collection  = "chunks_gcp"
  query_scope = "COLLECTION"

  fields {
    field_path = "__name__"
    order      = "ASCENDING"
  }

  fields {
    field_path = "embedding"
    vector_config {
      dimension = 768
      flat {}
    }
  }
}
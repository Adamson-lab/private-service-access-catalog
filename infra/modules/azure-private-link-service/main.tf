output "azure_pe_binding" {
  value = "${var.service_id}:${var.service_name}:port=${var.endpoint_port}"
}

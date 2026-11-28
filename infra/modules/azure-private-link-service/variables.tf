variable "service_id" {
  type        = string
  description = "Catalog service identifier"
}

variable "service_name" {
  type        = string
  description = "Azure Private Endpoint target DNS zone or group ID"
}

variable "endpoint_port" {
  type        = number
  description = "Service TCP port (1..65535)"
}

variable "service_id" {
  type        = string
  description = "Catalog service identifier"
}

variable "service_name" {
  type        = string
  description = "GCP Private Service Connect target service attachment or URI"
}

variable "consumer_vpc_ref" {
  type        = string
  description = "Consumer VPC network reference"
}

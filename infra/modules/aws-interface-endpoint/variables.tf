variable "service_id" {
  type        = string
  description = "Catalog service identifier"
}

variable "service_name" {
  type        = string
  description = "AWS PrivateLink VPC endpoint service name"
}

variable "consumer_vpc_ref" {
  type        = string
  description = "Consumer VPC reference identifier"
}

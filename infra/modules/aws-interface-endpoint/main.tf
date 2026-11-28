output "aws_endpoint_binding" {
  value = "${var.service_id}:${var.service_name}:${var.consumer_vpc_ref}"
}

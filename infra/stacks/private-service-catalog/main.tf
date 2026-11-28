terraform {
  required_version = ">= 1.6.0"
}

module "aws_pl" {
  source           = "../../modules/aws-interface-endpoint"
  service_id       = "svc-snowflake-aws-01"
  service_name     = "com.amazonaws.vpce.us-east-1.snowflake"
  consumer_vpc_ref = "vpc-prod-core-01"
}

module "az_pe" {
  source        = "../../modules/azure-private-link-service"
  service_id    = "svc-azsql-pe-02"
  service_name  = "privatelink.database.windows.net"
  endpoint_port = 1433
}

module "gcp_psc" {
  source           = "../../modules/gcp-psc-consumer"
  service_id       = "svc-alloydb-psc-03"
  service_name     = "alloydb.us-central1.rep.googleapis.com"
  consumer_vpc_ref = "vpc-shared-gcp-03"
}

output "private_catalog_summary" {
  value = "${module.aws_pl.aws_endpoint_binding} | ${module.az_pe.azure_pe_binding} | ${module.gcp_psc.gcp_psc_binding}"
}

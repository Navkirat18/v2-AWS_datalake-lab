terraform {
  backend "s3" {
    bucket  = "datalake-dev-tf-state-519638528310"
    key     = "dev/terraform.tfstate"
    region  = "ap-south-1"
    encrypt = true
  }
}


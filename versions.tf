provider "aws" {
  region = "ap-south-1"

  default_tags {
    tags = {
      Project     = "datalake"
      Environment = "dev"
      ManagedBy   = "terraform"
    }
  }
}
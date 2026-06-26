resource "aws_glue_trigger" "start_trigger" {

  name          = "${var.project_name}-${var.environment}-start"
  workflow_name = var.workflow_name
  type          = "ON_DEMAND"

  actions {
    job_name = var.extract_job_name
  }
}

resource "aws_glue_trigger" "pii_trigger" {

  name          = "${var.project_name}-${var.environment}-pii"
  workflow_name = var.workflow_name
  type          = "CONDITIONAL"

  predicate {

    conditions {

      job_name = var.extract_job_name
      state    = "SUCCEEDED"

    }
  }

  actions {

    job_name = var.pii_job_name

  }
}

resource "aws_glue_trigger" "parquet_trigger" {

  name          = "${var.project_name}-${var.environment}-parquet"
  workflow_name = var.workflow_name
  type          = "CONDITIONAL"

  predicate {

    conditions {

      job_name = var.pii_job_name
      state    = "SUCCEEDED"

    }
  }

  actions {

    job_name = var.parquet_job_name

  }
}



resource "aws_glue_trigger" "crawler_trigger" {

  name          = "${var.project_name}-${var.environment}-crawler"

  workflow_name = var.workflow_name

  type = "CONDITIONAL"

  predicate {

    conditions {

      job_name = var.parquet_job_name

      state = "SUCCEEDED"

    }
  }

  actions {

    crawler_name = var.crawler_name

  }
}
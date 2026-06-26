import os
import boto3

from config import (
    LOCAL_SYNC_PATH,
    BUCKET_NAME,
    RAW_PREFIX,
    GLUE_WORKFLOW_NAME,
    START_GLUE_AFTER_UPLOAD
)

from logger import (
    upload,
    success,
    error,
    workflow
)

# ============================================================
# AWS CLIENTS
# ============================================================

s3 = boto3.client("s3")

glue = boto3.client("glue")

# ============================================================
# BUILD S3 KEY
# ============================================================

def build_s3_key(file_path):

    relative_path = os.path.relpath(

        file_path,

        LOCAL_SYNC_PATH

    )

    relative_path = relative_path.replace("\\", "/")

    return f"{RAW_PREFIX}/{relative_path}"

# ============================================================
# UPLOAD FILE
# ============================================================

def upload_file(file_path):

    try:

        s3_key = build_s3_key(file_path)

        upload(file_path)

        s3.upload_file(

            file_path,

            BUCKET_NAME,

            s3_key

        )

        success(

            f"s3://{BUCKET_NAME}/{s3_key}"

        )

        return True

    except Exception as ex:

        error(str(ex))

        return False

# ============================================================
# START GLUE WORKFLOW
# ============================================================

def start_workflow():

    if not START_GLUE_AFTER_UPLOAD:

        return False

    try:

        response = glue.start_workflow_run(

            Name=GLUE_WORKFLOW_NAME

        )

        workflow(

            f"Started : {response['RunId']}"

        )

        return True

    except Exception as ex:

        error(

            f"Workflow Error : {str(ex)}"

        )

        return False
# ============================================================
# COMPLETE PROCESS
# ============================================================

# ============================================================
# RETURN STATUS ONLY
# ============================================================

def process_upload(file_path):

    return upload_file(file_path)
import sys
import os
import re
import traceback
from io import BytesIO, StringIO
from datetime import datetime

import boto3
import pandas as pd

from awsglue.utils import getResolvedOptions

# ============================================================
# Glue Arguments
# ============================================================

args = getResolvedOptions(
    sys.argv,
    [
        "bucket_name",
        "raw_path",
        "processed_path"
    ]
)

BUCKET = args["bucket_name"]

RAW_PREFIX = args["raw_path"].rstrip("/") + "/"

PROCESSED_PREFIX = args["processed_path"].rstrip("/") + "/"

ERROR_PREFIX = "error/"

# ============================================================
# AWS Clients
# ============================================================

s3 = boto3.client("s3")

SUPPORTED_EXTENSIONS = {

    ".csv",

    ".tsv",

    ".json",

    ".xml",

    ".xlsx",

    ".xls"

}

SKIP_EXTENSIONS = {

    ".exe",

    ".dll",

    ".zip",

    ".rar",

    ".7z",

    ".pdf",

    ".png",

    ".jpg",

    ".jpeg",

    ".gif",

    ".mp3",

    ".mp4"

}

print("=" * 80)
print("AWS Glue Extract & Standardize Job")
print("=" * 80)
print(f"Bucket            : {BUCKET}")
print(f"Raw Prefix        : {RAW_PREFIX}")
print(f"Processed Prefix  : {PROCESSED_PREFIX}")
print("=" * 80)


# ============================================================
# Utility Functions
# ============================================================

def get_extension(key):

    return os.path.splitext(key)[1].lower()


def is_supported(key):

    return get_extension(key) in SUPPORTED_EXTENSIONS


def should_skip(key):

    return get_extension(key) in SKIP_EXTENSIONS


# ============================================================
# S3 File Scanner
# ============================================================

def list_files(prefix):

    paginator = s3.get_paginator("list_objects_v2")

    files = []

    print(f"\nScanning : s3://{BUCKET}/{prefix}\n")

    for page in paginator.paginate(

        Bucket=BUCKET,

        Prefix=prefix

    ):

        if "Contents" not in page:
            continue

        for obj in page["Contents"]:

            key = obj["Key"]

            if key.endswith("/"):
                continue

            if should_skip(key):

                print(f"[SKIPPED] {key}")

                continue

            if is_supported(key):

                files.append(key)

                print(f"[FOUND] {key}")

            else:

                print(f"[IGNORED] {key}")

    print("\n----------------------------------------")
    print(f"Supported Files : {len(files)}")
    print("----------------------------------------\n")

    return files


# ============================================================
# Path Builders
# ============================================================

def get_relative_path(key):

    return key.replace(

        RAW_PREFIX,

        "",

        1

    )


def processed_key(key):

    relative = get_relative_path(key)

    relative = os.path.splitext(relative)[0] + ".csv"

    return PROCESSED_PREFIX + relative


def error_key(key):

    relative = get_relative_path(key)

    return ERROR_PREFIX + relative


# ============================================================
# Error Handling
# ============================================================

def move_to_error(key):

    destination = error_key(key)

    print(f"Moving To Error : {destination}")

    s3.copy_object(

        Bucket=BUCKET,

        CopySource={

            "Bucket": BUCKET,

            "Key": key

        },

        Key=destination

    )

    # Keep raw file for audit.
    # We are NOT deleting it intentionally.

    # ============================================================
# File Readers
# ============================================================

def read_csv(bucket, key):

    obj = s3.get_object(
        Bucket=bucket,
        Key=key
    )

    return pd.read_csv(
        obj["Body"],
        dtype=str
    )


def read_tsv(bucket, key):

    obj = s3.get_object(
        Bucket=bucket,
        Key=key
    )

    return pd.read_csv(
        obj["Body"],
        sep="\t",
        dtype=str
    )


def read_json(bucket, key):

    obj = s3.get_object(
        Bucket=bucket,
        Key=key
    )

    return pd.read_json(
        obj["Body"]
    )


def read_xml(bucket, key):

    obj = s3.get_object(
        Bucket=bucket,
        Key=key
    )

    return pd.read_xml(
        obj["Body"]
    )


def read_excel(bucket, key):

    obj = s3.get_object(
        Bucket=bucket,
        Key=key
    )

    data = BytesIO(
        obj["Body"].read()
    )

    return pd.read_excel(
        data,
        dtype=str
    )


# ============================================================
# Generic Reader
# ============================================================

def read_file(key):

    extension = get_extension(key)

    print(f"Reading : {key}")

    if extension == ".csv":

        return read_csv(
            BUCKET,
            key
        )

    elif extension == ".tsv":

        return read_tsv(
            BUCKET,
            key
        )

    elif extension == ".json":

        return read_json(
            BUCKET,
            key
        )

    elif extension == ".xml":

        return read_xml(
            BUCKET,
            key
        )

    elif extension in [

        ".xlsx",

        ".xls"

    ]:

        return read_excel(
            BUCKET,
            key
        )

    raise Exception(
        f"Unsupported File : {key}"
    )


# ============================================================
# Validation
# ============================================================

def validate_dataframe(df):

    if df is None:

        raise Exception(
            "DataFrame is None."
        )

    if len(df.columns) == 0:

        raise Exception(
            "No Columns Found."
        )

    return df


    # ============================================================
# Column Standardization
# ============================================================

def standardize_columns(df):

    print("Standardizing Column Names...")

    columns = []

    for column in df.columns:

        new_column = str(column)

        new_column = new_column.strip()

        new_column = new_column.lower()

        new_column = re.sub(r"\s+", "_", new_column)

        new_column = re.sub(r"[^a-zA-Z0-9_]", "_", new_column)

        new_column = re.sub(r"_+", "_", new_column)

        new_column = new_column.strip("_")

        columns.append(new_column)

    df.columns = columns

    return df


# ============================================================
# Remove Empty Rows
# ============================================================

def remove_empty_rows(df):

    before = len(df)

    df = df.dropna(how="all")

    after = len(df)

    print(f"Removed Empty Rows : {before-after}")

    return df


# ============================================================
# Trim String Columns
# ============================================================

def trim_columns(df):

    for column in df.columns:

        if df[column].dtype == object:

            df[column] = (

                df[column]

                .astype(str)

                .str.strip()

            )

    return df


# ============================================================
# Replace Blank Values
# ============================================================

def replace_blank_values(df):

    df.replace(

        "",

        pd.NA,

        inplace=True

    )

    return df


# ============================================================
# Remove Duplicate Rows
# ============================================================

def remove_duplicates(df):

    before = len(df)

    df = df.drop_duplicates()

    after = len(df)

    print(f"Removed Duplicate Rows : {before-after}")

    return df


# ============================================================
# Convert Date Columns
# ============================================================

def detect_dates(df):

    for column in df.columns:

        try:

            converted = pd.to_datetime(

                df[column],

                errors="ignore"

            )

            df[column] = converted

        except:

            pass

    return df


# ============================================================
# Metadata
# ============================================================

def add_metadata(df, source_key):

    df["source_file"] = source_key

    df["processed_timestamp"] = datetime.utcnow()

    df["processed_date"] = datetime.utcnow().date()

    return df


# ============================================================
# Cleaning Pipeline
# ============================================================

def clean_dataframe(df, source_key):

    df = validate_dataframe(df)

    df = standardize_columns(df)

    df = trim_columns(df)

    df = replace_blank_values(df)

    df = remove_empty_rows(df)

    df = remove_duplicates(df)

    df = detect_dates(df)

    df = add_metadata(

        df,

        source_key

    )

    return df


# ============================================================
# CSV Writer
# ============================================================

# ============================================================
# CSV Writer
# ============================================================

def write_csv(df, target_key):

    print(f"Writing : {target_key}")

    csv_buffer = StringIO()

    df.to_csv(

        csv_buffer,

        index=False

    )

    s3.put_object(

        Bucket=BUCKET,

        Key=target_key,

        Body=csv_buffer.getvalue().encode("utf-8")

    )

    print("Upload Complete")


# ============================================================
# Process Single File
# ============================================================

def process_file(key):

    print("=" * 80)
    print(f"Processing : {key}")

    try:

        df = read_file(key)

        df = validate_dataframe(df)

        print(f"Rows Read : {len(df)}")

        df = clean_dataframe(

            df,

            key

        )

        print(f"Rows After Cleaning : {len(df)}")

        target_key = processed_key(key)

        write_csv(

            df,

            target_key

        )

        print(f"SUCCESS : {key}")

        return True

    except Exception as ex:

        print(f"FAILED : {key}")

        print(str(ex))

        traceback.print_exc()

        move_to_error(key)

        return False


# ============================================================
# Summary
# ============================================================

def print_summary(total, success, failed):

    print()
    print("=" * 80)
    print("JOB SUMMARY")
    print("=" * 80)

    print(f"Total Files      : {total}")
    print(f"Successful Files : {success}")
    print(f"Failed Files     : {failed}")

    print("=" * 80)
# ============================================================
# Main
# ============================================================

def main():

    print("\nScanning Raw Folder...\n")

    files = list_files(RAW_PREFIX)

    total = len(files)

    success = 0

    failed = 0

    if total == 0:

        print("No Supported Files Found.")

        return

    print(f"Total Files Found : {total}")

    print()

    for file in files:

        status = process_file(file)

        if status:

            success += 1

        else:

            failed += 1

    print_summary(

        total,

        success,

        failed

    )


# ============================================================
# Entry Point
# ============================================================

if __name__ == "__main__":

    print("=" * 80)

    print("STARTING GLUE JOB")

    print("=" * 80)

    try:

        main()

        print()

        print("=" * 80)

        print("JOB COMPLETED SUCCESSFULLY")

        print("=" * 80)

    except Exception as ex:

        print()

        print("=" * 80)

        print("JOB FAILED")

        print("=" * 80)

        print(str(ex))

        traceback.print_exc()

        raise



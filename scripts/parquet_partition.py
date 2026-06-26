import sys
import os
import traceback
from io import BytesIO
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
        "source_path",
        "target_path"
    ]
)

BUCKET = args["bucket_name"]

SOURCE_PREFIX = args["source_path"].rstrip("/") + "/"

TARGET_PREFIX = args["target_path"].rstrip("/") + "/"

# ============================================================
# AWS Client
# ============================================================

s3 = boto3.client("s3")

print("=" * 80)
print("AWS Glue Parquet Conversion Job")
print("=" * 80)
print(f"Bucket         : {BUCKET}")
print(f"Source Prefix  : {SOURCE_PREFIX}")
print(f"Target Prefix  : {TARGET_PREFIX}")
print("=" * 80)


# ============================================================
# Utility Functions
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

            if key.lower().endswith(".csv"):

                files.append(key)

                print(f"[FOUND] {key}")

    print("\n----------------------------------------")
    print(f"CSV Files Found : {len(files)}")
    print("----------------------------------------\n")

    return files


# ============================================================
# Path Builders
# ============================================================

def relative_path(key):

    return key.replace(

        SOURCE_PREFIX,

        "",

        1

    )


import re

def parquet_key(key):

    relative = relative_path(key)

    filename = os.path.basename(relative)

    table_name = os.path.splitext(filename)[0]

    # remove brackets
    table_name = re.sub(r"\(.*?\)", "", table_name)

    # spaces and hyphen -> underscore
    table_name = table_name.replace("-", "_")
    table_name = table_name.replace(" ", "_")

    # multiple underscores -> single
    table_name = re.sub(r"_+", "_", table_name)

    # remove non alphanumeric
    table_name = re.sub(r"[^a-zA-Z0-9_]", "", table_name)

    table_name = table_name.strip("_").lower()

    today = datetime.utcnow()

    return (
        f"{TARGET_PREFIX}"
        f"{table_name}/"
        f"year={today.year}/"
        f"month={today.month:02d}/"
        f"day={today.day:02d}/"
        f"data.parquet"
    )

# ============================================================
# CSV Reader
# ============================================================

def read_csv(key):

    obj = s3.get_object(

        Bucket=BUCKET,

        Key=key

    )

    return pd.read_csv(

        obj["Body"],

        dtype=str

    )


# ============================================================
# Parquet Writer
# ============================================================

def write_parquet(df, target_key):

    print(f"Writing : {target_key}")

    buffer = BytesIO()

    df.to_parquet(

        buffer,

        engine="pyarrow",

        index=False

    )

    buffer.seek(0)

    s3.put_object(

        Bucket=BUCKET,

        Key=target_key,

        Body=buffer.getvalue()

    )

    print("Upload Complete")


# ============================================================
# Process Single File
# ============================================================

def process_file(key):

    print("=" * 80)
    print(f"Processing : {key}")

    try:

        df = read_csv(key)

        if df.empty:

            print("Empty File. Skipping.")

            return True

        print(f"Rows : {len(df)}")

        target = parquet_key(key)

        write_parquet(

            df,

            target

        )

        print(f"SUCCESS : {target}")

        return True

    except Exception as ex:

        print(f"FAILED : {key}")

        print(str(ex))

        traceback.print_exc()

        return False


# ============================================================
# Summary
# ============================================================

def print_summary(

    total,

    success,

    failed

):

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

    print("\nScanning Curated PII Folder...\n")

    files = list_files(SOURCE_PREFIX)

    total = len(files)

    success = 0

    failed = 0

    if total == 0:

        print("No CSV Files Found.")

        return

    print(f"Total CSV Files : {total}")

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
    print("STARTING PARQUET CONVERSION JOB")
    print("=" * 80)

    try:

        main()

        print()
        print("=" * 80)
        print("PARQUET CONVERSION COMPLETED SUCCESSFULLY")
        print("=" * 80)

    except Exception as ex:

        print()
        print("=" * 80)
        print("PARQUET CONVERSION FAILED")
        print("=" * 80)

        print(str(ex))

        traceback.print_exc()

        raise
import sys
import os
import re
import traceback
from io import StringIO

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
        "processed_path",
        "curated_path"
    ]
)

BUCKET = args["bucket_name"]

PROCESSED_PREFIX = args["processed_path"].rstrip("/") + "/"

CURATED_PREFIX = args["curated_path"].rstrip("/") + "/"

ERROR_PREFIX = "error/"

# ============================================================
# AWS Client
# ============================================================

s3 = boto3.client("s3")

PII_COLUMNS = {

    "email",

    "email_id",

    "phone",

    "mobile",

    "mobile_number",

    "aadhaar",

    "aadhar",

    "pan",

    "passport",

    "credit_card",

    "card_number",

    "account_number"

}

print("=" * 80)
print("AWS Glue PII Masking Job")
print("=" * 80)
print(f"Bucket            : {BUCKET}")
print(f"Processed Prefix  : {PROCESSED_PREFIX}")
print(f"Curated Prefix    : {CURATED_PREFIX}")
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

        PROCESSED_PREFIX,

        "",

        1

    )


def curated_key(key):

    return CURATED_PREFIX + relative_path(key)


def error_key(key):

    return ERROR_PREFIX + relative_path(key)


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
# CSV Writer
# ============================================================

def write_csv(df, target_key):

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


# ============================================================
# Error Handling
# ============================================================

def move_to_error(source_key):

    destination = error_key(source_key)

    s3.copy_object(

        Bucket=BUCKET,

        CopySource={

            "Bucket": BUCKET,

            "Key": source_key

        },

        Key=destination

    )

    print(f"[ERROR] {destination}")


# ============================================================
# PII Masking Functions
# ============================================================

def mask_email(value):

    if pd.isna(value):
        return value

    value = str(value).strip()

    if "@" not in value:
        return value

    name, domain = value.split("@", 1)

    if len(name) <= 2:
        return "*" * len(name) + "@" + domain

    return (
        name[:2]
        + "*" * (len(name) - 2)
        + "@"
        + domain
    )


def mask_phone(value):

    if pd.isna(value):
        return value

    digits = re.sub(r"\D", "", str(value))

    if len(digits) < 4:
        return value

    return (
        digits[:2]
        + "*" * (len(digits) - 4)
        + digits[-2:]
    )


def mask_aadhaar(value):

    if pd.isna(value):
        return value

    digits = re.sub(r"\D", "", str(value))

    if len(digits) != 12:
        return value

    return "XXXXXXXX" + digits[-4:]


def mask_pan(value):

    if pd.isna(value):
        return value

    value = str(value).upper()

    if len(value) != 10:
        return value

    return value[:2] + "******" + value[-2:]


def mask_passport(value):

    if pd.isna(value):
        return value

    value = str(value)

    if len(value) <= 4:
        return "*" * len(value)

    return "*" * (len(value) - 4) + value[-4:]


def mask_credit_card(value):

    if pd.isna(value):
        return value

    digits = re.sub(r"\D", "", str(value))

    if len(digits) < 8:
        return value

    return "*" * (len(digits) - 4) + digits[-4:]


def mask_generic(value):

    if pd.isna(value):
        return value

    value = str(value)

    if len(value) <= 4:
        return "*" * len(value)

    return "*" * (len(value) - 4) + value[-4:]


# ============================================================
# Apply Masking
# ============================================================

def apply_masking(df):

    for column in df.columns:

        name = column.lower().strip()

        if name not in PII_COLUMNS:
            continue

        print(f"Masking : {column}")

        if "email" in name:

            df[column] = df[column].apply(mask_email)

        elif "phone" in name or "mobile" in name:

            df[column] = df[column].apply(mask_phone)

        elif "aadhaar" in name or "aadhar" in name:

            df[column] = df[column].apply(mask_aadhaar)

        elif "pan" in name:

            df[column] = df[column].apply(mask_pan)

        elif "passport" in name:

            df[column] = df[column].apply(mask_passport)

        elif "credit" in name or "card" in name:

            df[column] = df[column].apply(mask_credit_card)

        else:

            df[column] = df[column].apply(mask_generic)

    return df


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

        print(f"Rows Read : {len(df)}")

        df = apply_masking(df)

        target = curated_key(key)

        write_csv(

            df,

            target

        )

        print(f"SUCCESS : {target}")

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

    print("\nScanning Processed Folder...\n")

    files = list_files(PROCESSED_PREFIX)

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
    print("STARTING PII MASKING JOB")
    print("=" * 80)

    try:

        main()

        print()
        print("=" * 80)
        print("PII MASKING COMPLETED SUCCESSFULLY")
        print("=" * 80)

    except Exception as ex:

        print()
        print("=" * 80)
        print("PII MASKING FAILED")
        print("=" * 80)

        print(str(ex))

        traceback.print_exc()

        raise



import os
import logging

from config import LOG_DIR, LOG_FILE

# ============================================================
# CREATE LOG DIRECTORY
# ============================================================

os.makedirs(

    LOG_DIR,

    exist_ok=True

)

# ============================================================
# LOGGER
# ============================================================

logger = logging.getLogger(

    "SharePointSync"

)

logger.setLevel(

    logging.INFO

)

logger.handlers.clear()

# ============================================================
# FILE HANDLER
# ============================================================

file_handler = logging.FileHandler(

    LOG_FILE,

    encoding="utf-8"

)

file_handler.setLevel(

    logging.INFO

)

# ============================================================
# CONSOLE HANDLER
# ============================================================

console_handler = logging.StreamHandler()

console_handler.setLevel(

    logging.INFO

)

# ============================================================
# FORMATTER
# ============================================================

formatter = logging.Formatter(

    "%(asctime)s | %(levelname)s | %(message)s",

    "%Y-%m-%d %H:%M:%S"

)

file_handler.setFormatter(

    formatter

)

console_handler.setFormatter(

    formatter

)

logger.addHandler(

    file_handler

)

logger.addHandler(

    console_handler

)

logger.propagate = False

# ============================================================
# HELPERS
# ============================================================

def line():

    logger.info(

        "=" * 80

    )


def info(message):

    logger.info(

        message

    )


def warning(message):

    logger.warning(

        message

    )


def error(message):

    logger.error(

        message

    )


def success(message):

    logger.info(

        f"SUCCESS : {message}"

    )


def skipped(message):

    logger.info(

        f"SKIPPED : {message}"

    )


def upload(message):

    logger.info(

        f"UPLOAD : {message}"

    )


def workflow(message):

    logger.info(

        f"WORKFLOW : {message}"

    )


# ============================================================
# STARTUP
# ============================================================

line()

info("SharePoint Sync Logger Started")

info(f"Log File : {LOG_FILE}")

line()
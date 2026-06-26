import os

# ============================================================
# LOCAL SHAREPOINT SYNC FOLDER
# ============================================================

LOCAL_SYNC_PATH = (
    r"C:\Users\shekhar.g\RAH Infotech Pvt. Ltd\Cloud Team - Cloud view"
)

# ============================================================
# AWS CONFIGURATION
# ============================================================

AWS_REGION = "ap-south-1"

BUCKET_NAME = "datalake-dev-519638528310"

RAW_PREFIX = "raw"

GLUE_WORKFLOW_NAME = "datalake-dev-workflow"

# ============================================================
# SUPPORTED FILES
# ============================================================

SUPPORTED_EXTENSIONS = {

    ".csv",

    ".xls",

    ".xlsx"

}

# ============================================================
# IGNORE FILES / FOLDERS
# ============================================================

IGNORE_FOLDERS = {

    ".git",

    ".venv",

    "__pycache__"

}

# ============================================================
# STATE FILE
# ============================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STATE_FILE = os.path.join(

    BASE_DIR,

    "state.json"

)

# ============================================================
# LOG FILE
# ============================================================

LOG_DIR = os.path.join(

    BASE_DIR,

    "logs"

)

LOG_FILE = os.path.join(

    LOG_DIR,

    "sync.log"

)

# ============================================================
# WATCHDOG SETTINGS
# ============================================================

WATCH_RECURSIVE = True

DEBOUNCE_SECONDS = 5

# ============================================================
# UPLOAD SETTINGS
# ============================================================

OVERWRITE_EXISTING = True

START_GLUE_AFTER_UPLOAD = True

# ============================================================
# VALIDATION
# ============================================================

if not os.path.exists(LOCAL_SYNC_PATH):

    raise FileNotFoundError(

        f"SharePoint Sync Folder Not Found:\n{LOCAL_SYNC_PATH}"

    )
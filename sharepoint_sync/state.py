import json
import os

from config import STATE_FILE
from logger import info, warning

# ============================================================
# CREATE STATE FILE
# ============================================================

if not os.path.exists(STATE_FILE):

    with open(

        STATE_FILE,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            {},

            file,

            indent=4

        )


# ============================================================
# LOAD STATE
# ============================================================

def load_state():

    try:

        with open(

            STATE_FILE,

            "r",

            encoding="utf-8"

        ) as file:

            data = json.load(file)

            if isinstance(data, dict):

                return data

            return {}

    except Exception:

        return {}


# ============================================================
# SAVE STATE
# ============================================================

def save_state(state):

    with open(

        STATE_FILE,

        "w",

        encoding="utf-8"

    ) as file:

        json.dump(

            state,

            file,

            indent=4

        )


# ============================================================
# FILE MODIFIED TIME
# ============================================================

def get_file_timestamp(file_path):

    return str(

        os.path.getmtime(file_path)

    )


# ============================================================
# FILE CHANGED?
# ============================================================

def is_modified(file_path):

    state = load_state()

    timestamp = get_file_timestamp(file_path)

    if file_path not in state:

        return True

    return state[file_path] != timestamp


# ============================================================
# UPDATE STATE
# ============================================================

def update_state(file_path):

    state = load_state()

    state[file_path] = get_file_timestamp(file_path)

    save_state(state)

    info(f"State Updated : {file_path}")


# ============================================================
# REMOVE FILE
# ============================================================

def remove_state(file_path):

    state = load_state()

    if file_path in state:

        del state[file_path]

        save_state(state)

        warning(f"Removed From State : {file_path}")


# ============================================================
# RESET STATE
# ============================================================

def reset_state():

    save_state({})

    warning("State Reset Completed")


# ============================================================
# TOTAL FILES
# ============================================================

def total_files():

    return len(load_state())
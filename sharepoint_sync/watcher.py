import os
import time

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from config import (

    LOCAL_SYNC_PATH,

    SUPPORTED_EXTENSIONS,

    IGNORE_FOLDERS,

    DEBOUNCE_SECONDS

)

from logger import (

    line,

    info,

    warning,

    success,

    skipped,

    error

)

from state import (

    is_modified,

    update_state

)

from uploader import (

    process_upload

)

# ============================================================
# SHAREPOINT WATCHER
# ============================================================

class SharePointWatcher(FileSystemEventHandler):

    def __init__(self):

        super().__init__()

        self.last_event = {}

    # ========================================================

    def should_ignore(self, path):

        path = path.lower()

        for folder in IGNORE_FOLDERS:

            if folder.lower() in path:

                return True

        return False

    # ========================================================

    def is_supported(self, path):

        extension = os.path.splitext(path)[1].lower()

        return extension in SUPPORTED_EXTENSIONS

    # ========================================================

    def debounce(self, path):

        current = time.time()

        if path not in self.last_event:

            self.last_event[path] = current

            return False

        if current - self.last_event[path] < DEBOUNCE_SECONDS:

            return True

        self.last_event[path] = current

        return False

    # ========================================================

    def process(self, file_path):

        try:

            if not os.path.isfile(file_path):

                return

            if self.should_ignore(file_path):

                return

            if not self.is_supported(file_path):

                skipped(

                    f"Unsupported File : {file_path}"

                )

                return

            if self.debounce(file_path):

                return

            if not is_modified(file_path):

                skipped(

                    f"No Changes : {file_path}"

                )

                return

            info("")

            line()

            info(

                f"Detected : {file_path}"

            )

            status = process_upload(file_path)

            if status:

                update_state(file_path)

                success(

                    f"Uploaded : {file_path}"

                )

            else:

                error(

                    f"Upload Failed : {file_path}"

                )

            line()

        except Exception as ex:

            error(str(ex))

    # ========================================================

    def on_created(self, event):

        if event.is_directory:

            return

        self.process(

            event.src_path

        )

    # ========================================================

    def on_modified(self, event):

        if event.is_directory:

            return

        self.process(

            event.src_path

        )

    # ========================================================

    def on_moved(self, event):

        if event.is_directory:

            return

        self.process(

            event.dest_path

        )


# ============================================================
# START WATCHER
# ============================================================

def start_watcher():

    line()

    info("Starting SharePoint Watcher")

    info(f"Watching : {LOCAL_SYNC_PATH}")

    line()

    observer = Observer()

    observer.schedule(

        SharePointWatcher(),

        LOCAL_SYNC_PATH,

        recursive=True

    )

    observer.start()

    try:

        while True:

            time.sleep(1)

    except KeyboardInterrupt:

        observer.stop()

    observer.join()            
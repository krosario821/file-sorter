
import argparse
import logging
import shutil
import time
from pathlib import Path


RULES = [
    (lambda f: f.name.lower().startswith("cs101"), "School/CS101"),
    (lambda f: f.suffix.lower() in {".pdf", ".docx", ".doc", ".txt"}, "Documents/School"),
    (lambda f: f.suffix.lower() in {".py", ".cpp", ".java", ".js", ".c", ".h"}, "Projects/Code"),
    (lambda f: f.suffix.lower() in {".csv", ".xlsx", ".json"}, "Data"),
    (lambda f: f.suffix.lower() in {".zip", ".tar", ".gz", ".7z"}, "Archives"),
]
DEFAULT_FOLDER = "Unsorted"


TEMP_SUFFIXES = {".crdownload", ".part", ".tmp", ".download"}


BACKUP_DIR = None  

CHECK_INTERVAL = 3 


def pick_destination(file: Path) -> str:
    
    for test, folder in RULES:
        if test(file):
            return folder
    return DEFAULT_FOLDER


def unique_path(path: Path) -> Path:
    
    if not path.exists():
        return path
    n = 1
    while True:
        candidate = path.with_name(f"{path.stem} ({n}){path.suffix}")
        if not candidate.exists():
            return candidate
        n += 1


def sort_file(file: Path, dest_root: Path) -> None:
    
    target_dir = dest_root / pick_destination(file)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = unique_path(target_dir / file.name)
    try:
        if BACKUP_DIR:
            Path(BACKUP_DIR).mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, unique_path(Path(BACKUP_DIR) / file.name))
        shutil.move(str(file), str(target))
        logging.info("Moved %s -> %s", file.name, target)
    except (PermissionError, OSError) as err:
        
        logging.warning("Skipped %s (will retry): %s", file.name, err)


def scan_once(source: Path, dest_root: Path) -> None:
    
    for file in source.iterdir():
        if not file.is_file():
            continue  
        if file.suffix.lower() in TEMP_SUFFIXES or file.name.startswith("."):
            continue  
        sort_file(file, dest_root)


def main() -> None:
    parser = argparse.ArgumentParser(description="Sort files into folders by rules.")
    parser.add_argument("--source", default=str(Path.home() / "Downloads"))
    parser.add_argument("--dest", default=str(Path.home()))
    parser.add_argument("--once", action="store_true", help="scan once and exit")
    args = parser.parse_args()

    source, dest_root = Path(args.source), Path(args.dest)
    if not source.is_dir():
        raise SystemExit(f"Source folder not found: {source}")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s",
                        datefmt="%H:%M:%S")
    logging.info("Watching %s (Ctrl+C to stop)", source)

    try:
        while True:
            scan_once(source, dest_root)
            if args.once:
                break
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        logging.info("Stopped.")


if __name__ == "__main__":
    main()
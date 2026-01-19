import os
import hashlib
from typing import List, Dict, Tuple

# Extensions that we consider images
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".bmp")


def scan_directory(path: str) -> List[str]:
    """
    Go through all subfolders and return a list of paths to image files.
    """
    image_files: List[str] = []

    for root, _, files in os.walk(path):
        for name in files:
            if name.lower().endswith(IMAGE_EXTENSIONS):
                full_path = os.path.join(root, name)
                image_files.append(full_path)

    return image_files


def compute_hash(path: str) -> str:
    """
    Calculate SHA-256 hash for file path.
    Use block-by-block reading to make it work for large files.
    """
    sha = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            sha.update(chunk)
    return sha.hexdigest()


def find_duplicates(files: List[str]) -> List[List[str]]:
    """
    Find duplicate files by their SHA-256 hash.
    Returns a list of groups, where each group contains 2+ identical files.
    """
    hash_map: Dict[str, List[str]] = {}

    for path in files:
        file_hash = compute_hash(path)
        hash_map.setdefault(file_hash, []).append(path)

    duplicates: List[List[str]] = [
        group for group in hash_map.values() if len(group) > 1
    ]
    return duplicates


def validate_images(files: List[str]) -> Dict[str, List[Tuple[str, str]]]:
    """
    Check the list of image paths.
    Returns a dictionary with two lists:
    "valid": [path, ...]
    "invalid": [(path, reason), ...]
    Rules:
    - file must exist
    - extension with IMAGE_EXTENSIONS
    - file size > 0 bytes (empty file is considered "corrupt")
    """
    valid: List[Tuple[str, str]] = []
    invalid: List[Tuple[str, str]] = []

    for path in files:
        if not os.path.isfile(path):
            invalid.append((path, "missing"))
            continue

        if not path.lower().endswith(IMAGE_EXTENSIONS):
            invalid.append((path, "bad_extension"))
            continue

        try:
            size = os.path.getsize(path)
        except OSError:
            invalid.append((path, "unreadable"))
            continue

        if size <= 0:
            invalid.append((path, "empty_file"))
        else:
            valid.append((path, "ok"))

    return {"valid": valid, "invalid": invalid}


def generate_report(
    total_files: int,
    valid: List[Tuple[str, str]],
    invalid: List[Tuple[str, str]],
    duplicates: List[List[str]],
) -> str:
    """
    Generate a text report based on statistics.
    Returns a multi-line string, ready to print.
    """
    lines: List[str] = []
    lines.append("--- AI Dataset Inspector Report ---")
    lines.append("")
    lines.append(f"Total found files (with image extensions): {total_files}")
    lines.append(f"Valid images:   {len(valid)}")
    lines.append(f"Invalid images: {len(invalid)}")

    if invalid:
        lines.append("")
        lines.append("Invalid files (first few):")
        for path, reason in invalid[:5]:
            lines.append(f"  - {path}  [{reason}]")
        if len(invalid) > 5:
            lines.append(f"  ... and {len(invalid) - 5} more")

    if duplicates:
        lines.append("")
        lines.append(f"Duplicate groups: {len(duplicates)}")
        for idx, group in enumerate(duplicates, start=1):
            if not group:
                continue
            lines.append(f"  Group {idx}:")
            for path in group:
                lines.append(f"    - {path}")
    else:
        lines.append("")
        lines.append("No duplicate files detected ✓")

    lines.append("")
    lines.append("Analysis complete.")

    return "\n".join(lines)


def main() -> None:
    """
    Entry point: requests a directory path, runs the analysis, and prints a report.
    """
    directory = input("Enter directory path: ").strip()

    if not directory:
        print("No directory provided.")
        return

    if not os.path.isdir(directory):
        print("Path does not exist or is not a directory.")
        return

    image_files = scan_directory(directory)
    stats = validate_images(image_files)
    valid = stats["valid"]
    invalid = stats["invalid"]

    # To search for duplicates, take only those that are valid.
    valid_paths = [path for path, _ in valid]
    duplicates = find_duplicates(valid_paths)

    report = generate_report(
        total_files=len(image_files),
        valid=valid,
        invalid=invalid,
        duplicates=duplicates,
    )
    print(report)


if __name__ == "__main__":
    main()

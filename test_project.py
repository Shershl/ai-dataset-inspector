import os
from project import scan_directory, compute_hash, find_duplicates, validate_images
import pytest


def test_compute_hash_same_content(tmp_path):
    # two files with the same content
    file1 = tmp_path / "img1.jpg"
    file2 = tmp_path / "img2.jpg"
    content = b"test-image-content"

    file1.write_bytes(content)
    file2.write_bytes(content)

    h1 = compute_hash(str(file1))
    h2 = compute_hash(str(file2))

    assert h1 == h2  # hashes must match


def test_compute_hash_different_content(tmp_path):
    file1 = tmp_path / "a.jpg"
    file2 = tmp_path / "b.jpg"
    file1.write_bytes(b"aaa")
    file2.write_bytes(b"bbb")

    assert compute_hash(str(file1)) != compute_hash(str(file2))


def test_find_duplicates(tmp_path):
    # 3 files, 2 of them identical
    img1 = tmp_path / "img1.jpg"
    img2 = tmp_path / "img2.jpg"
    img3 = tmp_path / "img3.jpg"

    img1.write_bytes(b"same")
    img2.write_bytes(b"same")
    img3.write_bytes(b"different")

    files = [str(img1), str(img2), str(img3)]
    groups = find_duplicates(files)

    # there should be one group with two files
    assert len(groups) == 1
    group = groups[0]
    assert set(group) == {str(img1), str(img2)}


def test_validate_images(tmp_path):
    # valid file
    valid_img = tmp_path / "valid.jpg"
    valid_img.write_bytes(b"12345")

    # empty file (considered corrupted)
    empty_img = tmp_path / "empty.jpg"
    empty_img.write_bytes(b"")

    # wrong extension
    txt_file = tmp_path / "not_image.txt"
    txt_file.write_text("hello")

    files = [str(valid_img), str(empty_img), str(txt_file)]
    result = validate_images(files)

    valid = result["valid"]
    invalid = result["invalid"]

    # only one file is valid
    assert len(valid) == 1
    assert valid[0][0] == str(valid_img)

    # the other two should be in the invalid list
    invalid_paths = {path for path, _ in invalid}
    assert str(empty_img) in invalid_paths
    assert str(txt_file) in invalid_paths


def test_scan_directory_finds_only_images(tmp_path):
    img1 = tmp_path / "a.jpg"
    img2 = tmp_path / "b.png"
    other = tmp_path / "notes.txt"

    img1.write_bytes(b"aaa")
    img2.write_bytes(b"bbb")
    other.write_text("not image")

    found = scan_directory(str(tmp_path))

    # only find .jpg and .png
    assert str(img1) in found
    assert str(img2) in found
    assert str(other) not in found

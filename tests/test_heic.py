"""Tests for TIFF headers in HEIC Exif items."""

from io import BytesIO
from pathlib import Path

import pytest

from exifread.core.exceptions import InvalidExif
from exifread.core.heic import HEICExifFinder, find_heic_tiff

RESOURCES = Path(__file__).parent / "resources" / "heic"


@pytest.mark.parametrize("header", [b"II\x2a\x00", b"MM\x00\x2a"])
def test_tiff_header_byte_order(header):
    """Recognize the TIFF magic number in either byte order."""
    stream = BytesIO(b"prefix" + header + b"payload")
    stream.seek(6)

    assert find_heic_tiff(stream) == (6, header[:2])
    assert stream.tell() == 6
    assert stream.read(4) == header


@pytest.mark.parametrize(
    "header",
    [
        b"",
        b"I",
        b"II",
        b"II\x2a",
        b"MM",
        b"MM\x00",
        b"II\x00\x2a",
        b"MM\x2a\x00",
        b"bad!",
    ],
)
def test_invalid_tiff_header(header):
    """Reject truncated headers and magic numbers in the wrong byte order."""
    with pytest.raises(InvalidExif):
        find_heic_tiff(BytesIO(header))


def test_files_read_at_the_same_time():
    """Keep the boxes of one file apart from those of another."""
    # pylint: disable=protected-access
    first = RESOURCES / "mobile" / "iphone_13_pro_max.heic"
    second = RESOURCES / "spring_1440x960.heic"

    with open(first, "rb") as fh:
        expected = HEICExifFinder(fh).find_exif()

    with open(first, "rb") as fh, open(second, "rb") as other_fh:
        finder = HEICExifFinder(fh)
        parse_meta = finder._parse_meta

        def parse_meta_then_read_other(box):
            # what another thread can do before the location is looked up
            parse_meta(box)
            HEICExifFinder(other_fh).find_exif()

        finder._parse_meta = parse_meta_then_read_other
        assert finder.find_exif() == expected

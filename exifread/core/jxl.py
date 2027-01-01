"""
Find Exif data in a JPEG XL file
"""

from typing import Tuple

from exifread.core.exceptions import InvalidExif
from exifread.core.heic import HEICExifFinder


class JXLExifFinder(HEICExifFinder):
    """Find JPEG XL EXIF tags."""

    def find_exif(self) -> Tuple[int, bytes]:
        ftyp = self.expect_parse("ftyp")
        assert ftyp.major_brand == b"jxl "
        assert ftyp.minor_version == 0
        exif = self.expect_parse("Exif")

        # ISO/IEC 18181-2: the Exif payload starts with a big-endian
        # uint32 offset relative to the end of that field.
        if exif.size < 4:
            raise InvalidExif("Missing JPEG XL Exif TIFF offset.")
        self.file_handle.seek(exif.pos)
        offset_bytes = self.file_handle.read(4)
        if len(offset_bytes) != 4:
            raise InvalidExif("Truncated JPEG XL Exif TIFF offset.")
        offset = exif.pos + 4 + int.from_bytes(offset_bytes, "big")
        if offset + 8 > exif.after:
            raise InvalidExif("JPEG XL TIFF header is outside the Exif box.")

        self.file_handle.seek(offset)
        header = self.file_handle.read(8)
        if len(header) != 8 or header[:4] not in (b"II*\x00", b"MM\x00*"):
            raise InvalidExif("Invalid JPEG XL TIFF header.")
        return offset, header[:1]

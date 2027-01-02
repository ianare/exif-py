JPEG XL sample variants
=======================

The three ``test_0001_*`` images reuse the existing ``test_0001.jxl`` sample.
The original TIFF metadata and compressed codestream are unchanged.
The variants use a six-byte Exif prefix before the TIFF header, a 64-bit
extended Exif box size, or both. They exercise the JPEG XL container layout,
not newly generated EXIF tags.

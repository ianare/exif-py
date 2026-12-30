"""
Misc utilities.
"""


def make_string_uc(seq) -> str:
    """
    Special version to deal with the code in the first 8 bytes of a user comment.
    First 8 bytes gives coding system e.g. ASCII vs. JIS vs Unicode.
    """
    if not isinstance(seq, str):
        # Remove code from sequence only if it is valid
        coding = make_string(seq[:8]).upper()
        if coding in ("ASCII", "UNICODE", "JIS", ""):
            seq = seq[8:]
            if coding == "UNICODE" and bytes(seq[:2]) in (b"\xff\xfe", b"\xfe\xff"):
                try:
                    return bytes(seq).decode("utf-16").strip(" \x00")
                except UnicodeDecodeError:
                    pass
            elif coding == "JIS":
                # JIS text is ISO-2022-JP, but some software writes Shift_JIS
                for encoding in ("iso2022_jp_ext", "cp932"):
                    try:
                        text = bytes(seq).decode(encoding)
                    except (TypeError, ValueError):
                        continue
                    # an escape that is left over means damaged ISO-2022-JP
                    if "\x1b" not in text:
                        return text.strip(" \x00")
    # Preserve the legacy conversion for unmarked and unsupported encodings.
    return make_string(seq)


def make_string(seq) -> str:
    """
    Don't throw an exception when given an out of range character.
    """
    string = ""
    for char in seq:
        # Screen out non-printing characters
        try:
            if 32 <= char < 256:
                string += chr(char)
        except TypeError:
            pass

    # If no printing chars
    if not string:
        if isinstance(seq, list):
            string = "".join(map(str, seq))
            # Some UserComment lists only contain null bytes, nothing valuable to return
            if set(string) == {"0"}:
                return ""
        else:
            string = str(seq)

    # Clean undesirable characters on any end
    return string.strip(" \x00")

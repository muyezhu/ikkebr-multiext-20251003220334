from typing import Iterable
import os # Required for os.PathLike type hint
import re # For regex matching
from pathlib import Path
from multiext.parser import get_full_suffix, get_suffix_parts

def has_multipart_suffix(filename_or_path: str | os.PathLike) -> bool:
    """
    Checks if a filename or path has a multipart suffix (e.g., ".tar.gz").

    A multipart suffix is defined as a suffix containing more than one dot.
    Filenames like ".bashrc" are considered to have a single-part suffix.
    Filenames like ".config.json" are considered to have a multipart suffix.

    Args:
        filename_or_path: The filename or path string.

    Returns:
        True if the filename has a multipart suffix, False otherwise.

    Examples:
        >>> has_multipart_suffix("archive.tar.gz")
        True
        >>> has_multipart_suffix("image.jpeg")
        False
        >>> has_multipart_suffix("no_suffix_file")
        False
        >>> has_multipart_suffix(".bashrc") # Single part, even if it starts with dot
        False
        >>> has_multipart_suffix("archive.tar.gz.bak")
        True
        >>> has_multipart_suffix(".config.json") # Multipart
        True
    """
    suffix_parts = get_suffix_parts(filename_or_path)
    # A multipart suffix means more than one part in the list from get_suffix_parts
    # e.g. ".tar.gz" -> [".tar", ".gz"] (len 2)
    # e.g. ".jpeg" -> [".jpeg"] (len 1)
    # e.g. ".bashrc" -> [".bashrc"] (len 1)
    # e.g. ".config.json" -> [".config", ".json"] (len 2)
    return len(suffix_parts) > 1

def is_valid_multipart_suffix(
    filename_or_path: str | os.PathLike,
    valid_suffixes: Iterable[str] | str,
    case_sensitive: bool = False,
    strict: bool = True
) -> bool:
    """
    Validates if a filename's suffix matches any of the provided valid suffixes.

    This function can operate in two modes: strict and non-strict.
    - In `strict=True` mode (default), it checks if the filename *ends with* one of the `valid_suffixes`.
      This is useful for filenames with multiple dots where only the final parts matter (e.g., 'file.bom.cdx.json' and '.cdx.json').
    - In `strict=False` mode, it compares the *full suffix* (everything from the first dot)
      against `valid_suffixes`. For 'file.bom.cdx.json', the full suffix is '.bom.cdx.json'.

    Args:
        filename_or_path: The filename or path string.
        valid_suffixes: An iterable of valid suffixes (e.g., {".tar.gz", ".zip"})
                          or a single suffix string. Suffixes can be strings or regex patterns.
        case_sensitive: If True, the comparison is case-sensitive. Defaults to False.
        strict: If True (default), performs an `endswith` check. If False, compares the full suffix.

    Returns:
        True if the filename's suffix matches, False otherwise.

    Examples (Strict Mode):
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".cdx.json")
        True
        >>> is_valid_multipart_suffix("archive.tar.gz", ".tar.gz")
        True
        >>> is_valid_multipart_suffix("archive.gz", ".tar.gz")
        False
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".CDX.JSON", case_sensitive=False)
        True
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".CDX.JSON", case_sensitive=True)
        False

    Examples (Non-Strict Mode):
        >>> is_valid_multipart_suffix("archive.tar.gz", ".tar.gz", strict=False)
        True
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".cdx.json", strict=False)
        False
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".project.bom.cdx.json", strict=False)
        True
    """
    string_to_validate = Path(filename_or_path).name if strict else get_full_suffix(filename_or_path)

    if not string_to_validate:
        return False

    suffixes_to_check = [valid_suffixes] if isinstance(valid_suffixes, str) else valid_suffixes

    for vs_item in suffixes_to_check:
        if not vs_item:
            continue
        try:
            re.compile(vs_item)
            is_regex = True
        except re.error:
            is_regex = False

        flags = 0 if case_sensitive else re.IGNORECASE

        if is_regex:
            if strict:
                # In strict mode, we check if the string ends with the pattern.
                # We add `$` to the pattern if it's not already there to anchor it.
                pattern = vs_item if vs_item.endswith('$') else vs_item + '$'
                if re.search(pattern, string_to_validate, flags):
                    return True
            else:
                # In non-strict mode, we want a full match of the suffix.
                if re.fullmatch(vs_item, string_to_validate, flags):
                    return True
        else:
            # Plain string comparison
            s_to_compare = string_to_validate
            vs_to_compare = vs_item
            if not case_sensitive:
                s_to_compare = string_to_validate.lower()
                vs_to_compare = vs_item.lower()

            if strict:
                if s_to_compare.endswith(vs_to_compare):
                    return True
            else:
                if s_to_compare == vs_to_compare:
                    return True

    return False

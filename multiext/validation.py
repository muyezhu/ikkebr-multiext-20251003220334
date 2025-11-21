from typing import Iterable
import os  # Required for os.PathLike type hint
import re  # For regex matching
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


def is_regex(
        pattern: str
) -> bool:
    """
    Checks if the string is a regular expression.

    Attempt to compile the suffix item as a regex. This is a simple way to check if it might be a regex.
    More robust checking might be needed for complex scenarios.

    Args:
        pattern: The string to check.

    Returns:
        True if the string is a regular expression, False otherwise.
    """
    try:
        re.compile(pattern)
        return True
    except re.error:
        return False


def check_regex(
        vs_item: str,
        full_file_suffix: str,
        strict: bool,
        case_sensitive: bool
) -> bool:
    """
    Performs a check whether `full_file_suffix` matches (or endswith) the pattern `vs_item`.

    Args:
        vs_item: The pattern to check.
        full_file_suffix: The string to check.
        strict: Whether a full match is required.
        case_sensitive: Whether a case-sensitive match is required.

    Returns:
        True if the pattern matches, False otherwise.
    """
    flags = 0 if case_sensitive else re.IGNORECASE

    if strict:
        if re.fullmatch(vs_item, full_file_suffix, flags):
            return True
    else:
        # Check if suffix ends with pattern
        pattern = vs_item if vs_item.endswith('$') else vs_item + '$'
        if re.search(pattern, full_file_suffix, flags):
            return True

    return False


def check_string(
        vs_item: str,
        full_file_suffix: str,
        strict: bool,
        case_sensitive: bool
) -> bool:
    """
    Perform a plain string comparison between `vs_item` and `full_file_suffix`. If they are equal return `True`.
    If `full_file_suffix` ends with `vs_item` and `strict` is `False` return `True`.

    Args:
         vs_item: The substring to check.
         full_file_suffix: The full string to check.
         strict: Whether a full match is required.
         case_sensitive: Whether a case-sensitive match is required.
    """
    s_to_compare = full_file_suffix
    vs_to_compare = vs_item
    if not case_sensitive:
        s_to_compare = full_file_suffix.lower()
        vs_to_compare = vs_item.lower()

    if strict:
        if s_to_compare == vs_to_compare:
            return True
    else:
        if s_to_compare.endswith(vs_to_compare):
            return True

    return False


def is_valid_multipart_suffix(
        filename_or_path: str | os.PathLike,
        valid_suffixes: Iterable[str] | str,
        case_sensitive: bool = False,
        strict: bool = False
) -> bool:
    """
    Validate if a filename's suffix matches any of the provided valid suffixes.

    This function can operate in two modes: strict and non-strict.
    - When `strict=False` (default), it checks if the filename *ends with* one of the `valid_suffixes`.
      This is useful for filenames with multiple dots where only the final parts matter
      (e.g., 'file.bom.cdx.json' and '.cdx.json').
    - In `strict=True` mode, it compares the *full suffix* (everything from the first dot)
      against `valid_suffixes`. For example, 'file.bom.cdx.json', the full suffix is '.bom.cdx.json'.

    Args:
        filename_or_path: The filename or path string.
        valid_suffixes: An iterable of valid suffixes (e.g., {".tar.gz", ".zip"})
                          or a single suffix string. Suffixes can be strings or regex patterns.
        case_sensitive: If True, the comparison is case-sensitive. Defaults to False.
        strict: If False, performs an `endswith` check. If True, compares the full suffix. Defaults to False.

    Returns:
        True if the filename's suffix matches, False otherwise.

    Examples:
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".cdx.json", case_sensitive=True, strict=False)
        True
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".cdx.json", case_sensitive=True, strict=True)
        False
        >>> is_valid_multipart_suffix("archive.tar.gz", ".tar.gz", case_sensitive=False, strict=False)
        True
        >>> is_valid_multipart_suffix("archive.tar.gz", ".tar.gz", case_sensitive=False, strict=True)
        True
        >>> is_valid_multipart_suffix("archive.gz", ".tar.gz")
        False
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".CDX.JSON", case_sensitive=False, strict=False)
        True
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".CDX.JSON", case_sensitive=False, strict=True)
        False
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", ".CDX.JSON", case_sensitive=True, strict=False)
        False
    """
    full_file_suffix = get_full_suffix(filename_or_path)

    if not full_file_suffix:
        return False

    suffixes_to_check = [valid_suffixes] if isinstance(valid_suffixes, str) else valid_suffixes

    for vs_item in suffixes_to_check:
        if not vs_item:
            continue

        if is_regex(vs_item):
            if check_regex(vs_item, full_file_suffix, strict, case_sensitive):
                return True
        else:
            if check_string(vs_item, full_file_suffix, strict, case_sensitive):
                return True

    return False

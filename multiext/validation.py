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
    Validates if the suffix of a filename matches any of the provided valid suffixes.

    This function can work in two modes:
    - strict=True (default): Compares the complete suffix (e.g., ".tar.gz") against
      the valid suffixes. The entire suffix must match exactly.
    - strict=False: Checks if the filename ends with any of the valid suffixes,
      allowing for additional suffix parts before the matching suffix.

    It can perform case-sensitive or case-insensitive comparisons and also supports 
    regex matching for suffixes.

    Args:
        filename_or_path: The filename or path string.
        valid_suffixes: An iterable of valid suffixes (e.g., {".tar.gz", ".zip"})
                          or a single suffix string (e.g., ".tar.gz").
                          Each suffix should include the leading dot.
                          Suffixes can be strings or regex patterns.
        case_sensitive: If True, the comparison is case-sensitive. Defaults to False.
        strict: If True, the entire suffix must match. If False, the filename
                must end with the suffix. Defaults to True for backward compatibility.

    Returns:
        True if the filename's suffix matches any of the valid_suffixes,
        respecting case_sensitive, strict, and regex rules. False otherwise.
        Also returns False if the filename has no suffix (in strict mode) or 
        doesn't end with any valid suffix (in non-strict mode).

    Examples:
        >>> is_valid_multipart_suffix("archive.tar.gz", {".tar.gz", ".zip"})
        True
        >>> is_valid_multipart_suffix("archive.TAR.GZ", {".tar.gz", ".zip"}) # Case-insensitive by default
        True
        >>> is_valid_multipart_suffix("archive.TAR.GZ", {".tar.gz", ".zip"}, case_sensitive=True)
        False
        >>> is_valid_multipart_suffix("archive.tar.gz", ".tar.gz", case_sensitive=True)
        True
        >>> is_valid_multipart_suffix("image.jpeg", {".tar.gz", ".zip"})
        False
        >>> is_valid_multipart_suffix("archive.zip", ".zip") # Single suffix string
        True
        >>> is_valid_multipart_suffix("archive.zip", ".tar.gz")
        False
        >>> is_valid_multipart_suffix("no_suffix_file", {".tar.gz"})
        False
        >>> is_valid_multipart_suffix(".bashrc", {".bashrc", ".config"})
        True
        >>> is_valid_multipart_suffix("myfile.tar.zst", {".tar.zst", ".tar.gz"})
        True
        >>> is_valid_multipart_suffix("myfile.ZST", ".zst") # Validating against a simple suffix
        True
        >>> is_valid_multipart_suffix("myfile.zst", r".*\\.zst$", case_sensitive=False) # Regex example
        True
        >>> is_valid_multipart_suffix("myfile.ZST", r".*\\.zst$", case_sensitive=True) # Regex case-sensitive
        False
        >>> is_valid_multipart_suffix("myfile.ZST", r".*\\.ZST$", case_sensitive=True) # Regex case-sensitive
        True
        >>> # Non-strict mode examples (checking if filename ends with suffix)
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", {".cdx.json"}, strict=False)
        True
        >>> is_valid_multipart_suffix("my.project.bom.cdx.json", {".cdx.json"}, strict=True)
        False  # Full suffix is .project.bom.cdx.json
        >>> is_valid_multipart_suffix("archive.tar.gz.bak", {".tar.gz"}, strict=False)
        False  # Doesn't end with .tar.gz
        >>> is_valid_multipart_suffix("archive.tar.gz", {".gz"}, strict=False)
        True  # Ends with .gz
    """
    if strict:
        # Original behavior: compare the entire suffix
        full_file_suffix = get_full_suffix(filename_or_path)
        
        if not full_file_suffix:
            return False
        
        suffix_to_check = full_file_suffix
    else:
        # New behavior: check if filename ends with any of the valid suffixes
        # Get the filename as a string
        filename = str(Path(filename_or_path).name)
        
        if not filename:
            return False
        
        # We'll check against the filename directly
        suffix_to_check = filename

    suffixes_to_check = [valid_suffixes] if isinstance(valid_suffixes, str) else valid_suffixes

    for vs_item in suffixes_to_check:
        try:
            # Attempt to compile the suffix item as a regex
            # This is a simple way to check if it might be a regex.
            # More robust checking might be needed for complex scenarios.
            re.compile(vs_item)
            is_regex = True
        except re.error:
            is_regex = False

        if is_regex:
            flags = 0 if case_sensitive else re.IGNORECASE
            if strict:
                # In strict mode, match the entire suffix
                if re.fullmatch(vs_item, suffix_to_check, flags):
                    return True
            else:
                # In non-strict mode, check if filename ends with the pattern
                # Convert the pattern to an "ends with" pattern if not already
                if re.search(vs_item + r'$', suffix_to_check, flags):
                    return True
        else:
            # Plain string comparison
            if strict:
                # Original behavior: compare the entire suffix
                s_to_compare = suffix_to_check
                vs_to_compare = vs_item
                if not case_sensitive:
                    s_to_compare = suffix_to_check.lower()
                    vs_to_compare = vs_item.lower()
                
                if s_to_compare == vs_to_compare:
                    return True
            else:
                # New behavior: check if filename ends with the suffix
                filename_to_compare = suffix_to_check
                suffix_to_compare = vs_item
                if not case_sensitive:
                    filename_to_compare = suffix_to_check.lower()
                    suffix_to_compare = vs_item.lower()
                
                if filename_to_compare.endswith(suffix_to_compare):
                    return True

    return False

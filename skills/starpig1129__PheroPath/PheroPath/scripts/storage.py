"""
Storage abstraction layer for PheroPath.
Handles storing metadata via extended attributes (xattr) with a fallback
to a hidden sidecar file/directory (.pheropath/metadata.json) for compatibility.
"""

import json
import os
import sys
import platform
import hashlib
from typing import Dict, Any, Optional

try:
    import xattr  # type: ignore
    XATTR_AVAILABLE = True
except ImportError:
    XATTR_AVAILABLE = False
except OSError:
    # Some systems might have xattr module but fs doesn't support it
    XATTR_AVAILABLE = False

ATTR_NAME = "user.pheropath"
FALLBACK_DIR_NAME = ".pheropath"
FALLBACK_FILE_NAME = "metadata.json"

def _get_fallback_path(target_path: str) -> str:
    """Returns the path to the fallback JSON file for a given target.
    
    Strategy:
    1. Find the project root or common parent (simplification: use current working dir or target's dir).
    2. We will store metadata in a centralized .pheropath directory in the directory of the target file,
       or for directories, inside the directory itself?
       
       Better approach given the spec: "Create hidden folder .pheropath/ in project root" or relative.
       The spec says: "Create hidden folder .pheropath/ in project root."
       However, detecting "project root" is hard without context. 
       Let's use a local sidecar approach: For file /a/b/c.py, store in /a/b/.pheropath/metadata.json
       The metadata.json will be a key-value store where key is the filename.
    """
    if os.path.isdir(target_path):
        parent_dir = target_path
    else:
        parent_dir = os.path.dirname(os.path.abspath(target_path))
    
    return os.path.join(parent_dir, FALLBACK_DIR_NAME, FALLBACK_FILE_NAME)

def _load_fallback_data(json_path: str) -> Dict[str, Any]:
    if not os.path.exists(json_path):
        return {}
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}

def _save_fallback_data(json_path: str, data: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

def write_metadata(path: str, data: Dict[str, Any]) -> None:
    """Writes metadata to the file, using xattr if available, else fallback."""
    abs_path = os.path.abspath(path)
    json_payload = json.dumps(data)
    
    # Try xattr first
    if XATTR_AVAILABLE:
        try:
            # On Linux xattr takes bytes, on Mac it might differ but python-xattr handles it usually.
            # Using xattr standard library if available or pip package.
            # We assume 'xattr' package API: setxattr(path, name, value)
            xattr.setxattr(abs_path, ATTR_NAME, json_payload.encode('utf-8'))
            return
        except OSError:
            # Fallback if operation fails (e.g., file system doesn't support it)
            pass
    
    # Fallback to Sidecar
    fallback_path = _get_fallback_path(abs_path)
    all_data = _load_fallback_data(fallback_path)
    
    # Use relative path or filename as key? 
    # Using filename isn't unique if we have subdirs but here we place .pheropath in the SAME dir.
    # So filename is unique enough within that scope.
    if os.path.isdir(abs_path):
        key = "." # Special key for the directory itself
    else:
        key = os.path.basename(abs_path)
        
    all_data[key] = data
    _save_fallback_data(fallback_path, all_data)

def read_metadata(path: str) -> Optional[Dict[str, Any]]:
    """Reads metadata from the file."""
    abs_path = os.path.abspath(path)
    
    # Try xattr first
    if XATTR_AVAILABLE:
        try:
            raw = xattr.getxattr(abs_path, ATTR_NAME)
            return json.loads(raw.decode('utf-8'))
        except (OSError, KeyError):
            pass  # Not found or error -> check fallback

    # Check Fallback
    fallback_path = _get_fallback_path(abs_path)
    all_data = _load_fallback_data(fallback_path)
    
    if os.path.isdir(abs_path):
        key = "."
    else:
        key = os.path.basename(abs_path)
        
    return all_data.get(key)

def remove_metadata(path: str) -> bool:
    """Removes metadata."""
    abs_path = os.path.abspath(path)
    removed = False
    
    # Try xattr
    if XATTR_AVAILABLE:
        try:
            xattr.removexattr(abs_path, ATTR_NAME)
            removed = True
        except OSError:
            pass

    # Try Fallback
    fallback_path = _get_fallback_path(abs_path)
    if os.path.exists(fallback_path):
        all_data = _load_fallback_data(fallback_path)
        if os.path.isdir(abs_path):
            key = "."
        else:
            key = os.path.basename(abs_path)
            
        if key in all_data:
            del all_data[key]
            # If empty, maybe remove the file? keeping it simple for now.
            _save_fallback_data(fallback_path, all_data)
            removed = True
            
    return removed

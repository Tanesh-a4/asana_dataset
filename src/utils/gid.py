"""
GID (Globally Unique Identifier) generation utilities.

Asana uses numeric string GIDs (10-20 digits). For realism, we generate
16-digit numeric strings with a timestamp prefix for sortability.
"""

import time
import random
from typing import List, Set

# Track generated GIDs to ensure uniqueness
_generated_gids: Set[str] = set()


def generate_gid() -> str:
    """
    Generate a unique Asana-style GID.
    
    Format: 16-digit numeric string
    - First 10 digits: timestamp-based (milliseconds since epoch, truncated)
    - Last 6 digits: random for uniqueness
    
    Returns:
        A unique 16-digit numeric string GID.
    """
    max_attempts = 100
    
    for _ in range(max_attempts):
        # Use current time in milliseconds (last 10 digits)
        timestamp_part = str(int(time.time() * 1000))[-10:]
        
        # Random suffix for uniqueness
        random_part = str(random.randint(100000, 999999))
        
        gid = timestamp_part + random_part
        
        # Ensure uniqueness
        if gid not in _generated_gids:
            _generated_gids.add(gid)
            return gid
        
        # Small delay to change timestamp
        time.sleep(0.001)
    
    # Fallback: use fully random GID
    while True:
        gid = str(random.randint(1000000000000000, 9999999999999999))
        if gid not in _generated_gids:
            _generated_gids.add(gid)
            return gid


def generate_gid_batch(count: int) -> List[str]:
    """
    Generate a batch of unique GIDs efficiently.
    
    Args:
        count: Number of GIDs to generate.
        
    Returns:
        List of unique GIDs.
    """
    gids = []
    base_timestamp = int(time.time() * 1000)
    
    for i in range(count):
        max_attempts = 100
        
        for attempt in range(max_attempts):
            # Increment timestamp for each GID
            timestamp_part = str((base_timestamp + i + attempt) % 10000000000).zfill(10)
            random_part = str(random.randint(100000, 999999))
            gid = timestamp_part + random_part
            
            if gid not in _generated_gids:
                _generated_gids.add(gid)
                gids.append(gid)
                break
        else:
            # Fallback for edge cases
            while True:
                gid = str(random.randint(1000000000000000, 9999999999999999))
                if gid not in _generated_gids:
                    _generated_gids.add(gid)
                    gids.append(gid)
                    break
    
    return gids


def clear_gid_cache():
    """Clear the GID cache. Useful for testing."""
    global _generated_gids
    _generated_gids = set()


def get_gid_count() -> int:
    """Get the number of GIDs generated so far."""
    return len(_generated_gids)

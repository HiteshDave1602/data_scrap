"""
Helper utilities for scraping operations.
Includes retry logic, logging, and common functions.
"""

import time
import functools
import inspect
from datetime import datetime
from typing import Callable, Any


def log(message: str, level: str = "INFO"):
    """
    Print a timestamped log message.
    
    Args:
        message: The message to log
        level: Log level (INFO, WARNING, ERROR, SUCCESS)
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Color codes for different levels
    colors = {
        "INFO": "\033[94m",      # Blue
        "WARNING": "\033[93m",   # Yellow
        "ERROR": "\033[91m",     # Red
        "SUCCESS": "\033[92m",   # Green
    }
    reset = "\033[0m"
    
    color = colors.get(level, "")
    print(f"{color}[{timestamp}] [{level}] {message}{reset}")


def retry(max_attempts: int = 3, delay: float = 1.0, backoff: float = 2.0):
    """
    Decorator to retry a function on failure.
    
    Args:
        max_attempts: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff: Multiplier for delay after each retry
    
    Returns:
        Decorated function with retry logic
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts:
                        log(f"Attempt {attempt} failed: {str(e)}. Retrying in {current_delay}s...", "WARNING")
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        log(f"All {max_attempts} attempts failed for {func.__name__}", "ERROR")
            
            raise last_exception
        
        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            current_delay = delay
            last_exception = None
            
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts:
                        log(f"Attempt {attempt} failed: {str(e)}. Retrying in {current_delay}s...", "WARNING")
                        time.sleep(current_delay)
                        current_delay *= backoff
                    else:
                        log(f"All {max_attempts} attempts failed for {func.__name__}", "ERROR")
            
            raise last_exception
        
        # Return appropriate wrapper based on function type
        if inspect.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


def clean_text(text: str) -> str:
    """
    Clean and normalize text by removing extra whitespace.
    
    Args:
        text: Text to clean
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    return " ".join(text.split()).strip()


def safe_get(data: dict, *keys, default: Any = None) -> Any:
    """
    Safely get nested dictionary values.
    
    Args:
        data: Dictionary to query
        *keys: Sequence of keys to traverse
        default: Default value if key not found
    
    Returns:
        Value at the nested key or default
    """
    result = data
    for key in keys:
        if isinstance(result, dict):
            result = result.get(key)
            if result is None:
                return default
        else:
            return default
    return result if result is not None else default


if __name__ == "__main__":
    # Test logging
    log("This is an info message")
    log("This is a warning", "WARNING")
    log("This is an error", "ERROR")
    log("This is a success message", "SUCCESS")
    
    # Test clean_text
    print("\nTesting clean_text:")
    print(f"'{clean_text('  Hello    World  ')}'")
    
    # Test safe_get
    print("\nTesting safe_get:")
    test_dict = {'a': {'b': {'c': 'value'}}}
    print(safe_get(test_dict, 'a', 'b', 'c'))
    print(safe_get(test_dict, 'a', 'x', 'y', default='not found'))

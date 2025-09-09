"""Utility functions for the kira engineer."""
import os
import sys
import logging
from typing import Optional

logger = logging.getLogger(__name__)


def get_podman_url() -> str:
    """Get the Podman URL from environment variables or return default.
    
    Returns:
        The Podman URL string.
    """
    # Check environment variable first
    podman_url = os.environ.get("PODMAN_URL")
    
    if podman_url:
        return podman_url
    
    # Try common default locations
    user_podman_socket = f"unix:///run/user/{os.getuid()}/podman/podman.sock"
    system_podman_socket = "unix:///run/podman/podman.sock"
    
    # Check if user socket exists
    if os.path.exists(user_podman_socket.replace("unix://", "")):
        return user_podman_socket
    
    # Check if system socket exists
    if os.path.exists(system_podman_socket.replace("unix://", "")):
        return system_podman_socket
    
    # Return default
    return "unix:///run/user/1000/podman/podman.sock"


def setup_logging(level: int = logging.INFO) -> None:
    """Set up logging for the application.
    
    Args:
        level: The logging level to set.
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )


def validate_image_name(image_name: str) -> bool:
    """Validate an image name.
    
    Args:
        image_name: The image name to validate.
        
    Returns:
        True if valid, False otherwise.
    """
    if not image_name or not isinstance(image_name, str):
        return False
    
    # Basic validation - check if it contains at least a slash or a tag
    return ":" in image_name or "/" in image_name or "." in image_name


def get_default_command(image_name: str) -> Optional[str]:
    """Get a default command for an image.
    
    Args:
        image_name: The image name.
        
    Returns:
        A default command or None.
    """
    # Common defaults based on image names
    if "alpine" in image_name.lower():
        return "/bin/sh"
    elif "ubuntu" in image_name.lower() or "debian" in image_name.lower():
        return "/bin/bash"
    elif "python" in image_name.lower():
        return "python"
    elif "node" in image_name.lower():
        return "node"
    
    return None
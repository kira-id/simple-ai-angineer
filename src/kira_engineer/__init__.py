"""Kira Engineer - A robust Python library for interacting with Podman containers."""

from .main import ContainerInteractor, container_context
from .utils import get_podman_url, setup_logging, validate_image_name
from .exceptions import (
    ContainerInteractorError,
    ConnectionError,
    ImagePullError,
    ContainerCreateError,
    ContainerStartError,
    ContainerStopError,
    ContainerRemoveError,
    CommandExecutionError
)

__version__ = "0.1.0"
__author__ = "Your Name"
__email__ = "your.email@example.com"

__all__ = [
    "ContainerInteractor",
    "container_context",
    "get_podman_url",
    "setup_logging",
    "validate_image_name",
    "ContainerInteractorError",
    "ConnectionError",
    "ImagePullError",
    "ContainerCreateError",
    "ContainerStartError",
    "ContainerStopError",
    "ContainerRemoveError",
    "CommandExecutionError"
]
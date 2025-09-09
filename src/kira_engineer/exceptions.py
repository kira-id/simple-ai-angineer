"""Custom exceptions for the kira engineer."""
from typing import Optional


class ContainerInteractorError(Exception):
    """Base exception for container interactor errors."""
    
    def __init__(self, message: str, original_exception: Optional[Exception] = None):
        super().__init__(message)
        self.original_exception = original_exception


class ConnectionError(ContainerInteractorError):
    """Raised when connection to Podman service fails."""
    pass


class ImagePullError(ContainerInteractorError):
    """Raised when failing to pull an image."""
    pass


class ContainerCreateError(ContainerInteractorError):
    """Raised when failing to create a container."""
    pass


class ContainerStartError(ContainerInteractorError):
    """Raised when failing to start a container."""
    pass


class ContainerStopError(ContainerInteractorError):
    """Raised when failing to stop a container."""
    pass


class ContainerRemoveError(ContainerInteractorError):
    """Raised when failing to remove a container."""
    pass


class CommandExecutionError(ContainerInteractorError):
    """Raised when command execution fails."""
    pass
"""Main module for interacting with Podman containers."""
import sys
import logging
from typing import Optional, Tuple, Any
from contextlib import contextmanager

try:
    from podman import PodmanClient
    from podman.domain.containers import Container
    from podman.errors import APIError, NotFound, ImageNotFound
except ImportError:
    print("The podman library is not installed. Please install it with: pip install podman")
    sys.exit(1)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContainerInteractor:
    """A class to manage Podman container interactions."""

    def __init__(self, podman_url: str = "unix:///run/user/1000/podman/podman.sock"):
        """Initialize the ContainerInteractor.

        Args:
            podman_url: The URL to the Podman service.
        """
        self.podman_url = podman_url
        self.client: Optional[PodmanClient] = None

    def connect(self) -> bool:
        """Establish connection to the Podman service.

        Returns:
            True if connection successful, False otherwise.
        """
        try:
            self.client = PodmanClient(base_url=self.podman_url)
            # Test connection
            self.client.version()
            logger.info("Successfully connected to Podman service")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Podman service: {e}")
            return False

    def disconnect(self) -> None:
        """Close the connection to the Podman service."""
        if self.client:
            self.client.close()
            logger.info("Disconnected from Podman service")

    def pull_image(self, image_name: str) -> bool:
        """Pull a container image.

        Args:
            image_name: Name of the image to pull.

        Returns:
            True if successful, False otherwise.
        """
        if not self.client:
            logger.error("Not connected to Podman service")
            return False

        try:
            logger.info(f"Pulling image: {image_name}")
            self.client.images.pull(image_name)
            logger.info(f"Successfully pulled image: {image_name}")
            return True
        except ImageNotFound:
            logger.error(f"Image not found: {image_name}")
            return False
        except Exception as e:
            logger.error(f"Failed to pull image {image_name}: {e}")
            return False

    def create_container(
        self, 
        image_name: str, 
        command: Optional[str] = None,
        **kwargs: Any
    ) -> Optional[Container]:
        """Create a container from an image.

        Args:
            image_name: Name of the image to use.
            command: Command to run in the container.
            **kwargs: Additional arguments to pass to container creation.

        Returns:
            Container object if successful, None otherwise.
        """
        if not self.client:
            logger.error("Not connected to Podman service")
            return None

        # Add default configurations that help with rootless containers
        default_kwargs = {
            "tty": True,
            "stdin_open": True,
        }
        
        # Merge default kwargs with provided kwargs
        # Provided kwargs will override defaults if there are conflicts
        merged_kwargs = {**default_kwargs, **kwargs}

        try:
            logger.info(f"Creating container from image: {image_name}")
            container = self.client.containers.create(
                image=image_name,
                command=command,
                **merged_kwargs
            )
            logger.info(f"Successfully created container: {container.id}")
            return container
        except ImageNotFound:
            logger.error(f"Image not found: {image_name}")
            return None
        except Exception as e:
            logger.error(f"Failed to create container from {image_name}: {e}")
            return None

    def create_container_with_subprocess(
        self,
        image_name: str,
        command: Optional[str] = None,
        **kwargs: Any
    ) -> Optional[str]:
        """Create a container using subprocess as fallback.

        Args:
            image_name: Name of the image to use.
            command: Command to run in the container.
            **kwargs: Additional arguments (ignored in this implementation).

        Returns:
            Container ID if successful, None otherwise.
        """
        import subprocess
        import json
        
        try:
            # Build command
            cmd = ["podman", "create", image_name]
            if command:
                # If command is a string, split it
                if isinstance(command, str):
                    cmd.extend(command.split())
                # If command is a list, extend with it
                elif isinstance(command, list):
                    cmd.extend(command)
            
            logger.info(f"Creating container with subprocess: {' '.join(cmd)}")
            
            # Run command
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                container_id = result.stdout.strip()
                logger.info(f"Successfully created container with subprocess: {container_id}")
                return container_id
            else:
                logger.error(f"Failed to create container with subprocess: {result.stderr}")
                return None
        except Exception as e:
            logger.error(f"Exception in subprocess container creation: {e}")
            return None

    def start_container(self, container: Container) -> bool:
        """Start a container.

        Args:
            container: Container object to start.

        Returns:
            True if successful, False otherwise.
        """
        try:
            logger.info(f"Starting container: {container.id}")
            container.start()
            logger.info(f"Successfully started container: {container.id}")
            return True
        except Exception as e:
            error_msg = str(e)
            # Provide more specific error messages for common issues
            if "permission denied" in error_msg.lower() or "oci permission denied" in error_msg.lower():
                logger.error(f"Failed to start container {container.id}: {e}")
                logger.error(
                    "This appears to be a permission issue with Podman. "
                    "Common solutions include:\n"
                    "1. Check that your user has the necessary permissions\n"
                    "2. Ensure Podman is properly configured for rootless containers\n"
                    "3. Try running 'podman unshare' to initialize rootless environment\n"
                    "4. Check that /etc/subuid and /etc/subgid are properly configured\n"
                    "5. Ensure the container image is not corrupted"
                )
            else:
                logger.error(f"Failed to start container {container.id}: {e}")
            return False

    def stop_container(self, container: Container, timeout: int = 10) -> bool:
        """Stop a container.

        Args:
            container: Container object to stop.
            timeout: Seconds to wait for container to stop before killing.

        Returns:
            True if successful, False otherwise.
        """
        try:
            logger.info(f"Stopping container: {container.id}")
            container.stop(timeout=timeout)
            logger.info(f"Successfully stopped container: {container.id}")
            return True
        except Exception as e:
            logger.error(f"Failed to stop container {container.id}: {e}")
            return False

    def remove_container(self, container: Container, force: bool = False) -> bool:
        """Remove a container.

        Args:
            container: Container object to remove.
            force: Force removal if container is running.

        Returns:
            True if successful, False otherwise.
        """
        try:
            logger.info(f"Removing container: {container.id}")
            container.remove(force=force)
            logger.info(f"Successfully removed container: {container.id}")
            return True
        except Exception as e:
            logger.error(f"Failed to remove container {container.id}: {e}")
            return False

    def execute_command(
        self, 
        container: Container, 
        cmd: str,
        stdin: Optional[str] = None
    ) -> Tuple[bool, str, str]:
        """Execute a command in a running container.

        Args:
            container: Container object to execute command in.
            cmd: Command to execute.
            stdin: Optional input to send to the command.

        Returns:
            Tuple of (success, stdout, stderr).
        """
        try:
            logger.info(f"Executing command in container {container.id}: {cmd}")
            
            # For commands with stdin input, we need a different approach
            # due to limitations in the Podman Python SDK's exec_run method
            if stdin is not None:
                # Use subprocess approach for commands that require stdin
                import subprocess
                import json
                
                # Prepare the exec command
                exec_cmd = ["podman", "exec", "-i", container.id] + cmd.split()
                
                logger.info(f"Executing with subprocess: {' '.join(exec_cmd)}")
                
                # Run the command with stdin input
                process = subprocess.Popen(
                    exec_cmd,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True
                )
                
                # Send stdin data and get output
                stdout_data, stderr_data = process.communicate(input=stdin)
                exit_code = process.returncode
                
                success = exit_code == 0
                
                if success:
                    logger.info(f"Command executed successfully in container {container.id}")
                else:
                    logger.warning(f"Command failed in container {container.id} with exit code {exit_code}")
                    
                return success, stdout_data, stderr_data
            else:
                # Execute the command normally for commands without stdin
                result = container.exec_run(
                    cmd=cmd,
                    demux=True  # Separate stdout and stderr
                )
                
                # Get output - result is a tuple of (exit_code, (stdout, stderr))
                if isinstance(result, tuple) and len(result) == 2:
                    exit_code, output = result
                    if isinstance(output, tuple) and len(output) == 2:
                        stdout_data, stderr_data = output
                    else:
                        stdout_data, stderr_data = output, b""
                else:
                    # Handle case where result is an object with attributes
                    exit_code = getattr(result, 'exit_code', -1)
                    output = getattr(result, 'output', (b"", b""))
                    if isinstance(output, tuple) and len(output) == 2:
                        stdout_data, stderr_data = output
                    else:
                        stdout_data, stderr_data = b"", b""
                
                # Process output
                stdout = stdout_data.decode("utf-8") if isinstance(stdout_data, bytes) else str(stdout_data)
                stderr = stderr_data.decode("utf-8") if isinstance(stderr_data, bytes) else str(stderr_data)
                
                success = exit_code == 0
                
                if success:
                    logger.info(f"Command executed successfully in container {container.id}")
                else:
                    logger.warning(f"Command failed in container {container.id} with exit code {exit_code}")
                    
                return success, stdout, stderr
        except Exception as e:
            logger.error(f"Failed to execute command in container {container.id}: {e}")
            return False, "", str(e)

    def interact_with_container(
        self,
        container: Container,
        command: str = "/bin/sh"
    ) -> Tuple[bool, str, str]:
        """Interact with a container via stdin/stdout.

        Args:
            container: Container object to interact with.
            command: Command to run for interaction (default: /bin/sh).

        Returns:
            Tuple of (success, stdout, stderr).
        """
        try:
            logger.info(f"Starting interactive session with container {container.id}")
            
            # For true interactive sessions, we would need to attach to the container
            # This is a simplified version that executes the command
            result = container.exec_run(
                cmd=command,
                stdin=True,
                stdout=True,
                stderr=True,
                demux=True
            )
            
            # Get output - result is a tuple of (exit_code, (stdout, stderr))
            if isinstance(result, tuple) and len(result) == 2:
                exit_code, output = result
                if isinstance(output, tuple) and len(output) == 2:
                    stdout_data, stderr_data = output
                else:
                    stdout_data, stderr_data = output, b""
            else:
                # Handle case where result is an object with attributes
                exit_code = getattr(result, 'exit_code', -1)
                output = getattr(result, 'output', (b"", b""))
                if isinstance(output, tuple) and len(output) == 2:
                    stdout_data, stderr_data = output
                else:
                    stdout_data, stderr_data = b"", b""
            
            # Process output
            stdout = stdout_data.decode("utf-8") if isinstance(stdout_data, bytes) else str(stdout_data)
            stderr = stderr_data.decode("utf-8") if isinstance(stderr_data, bytes) else str(stderr_data)
            
            success = exit_code == 0
            
            if success:
                logger.info(f"Interactive session completed successfully with container {container.id}")
            else:
                logger.warning(f"Interactive session failed with container {container.id}")
                
            return success, stdout, stderr
        except Exception as e:
            logger.error(f"Failed to interact with container {container.id}: {e}")
            return False, "", str(e)


@contextmanager
def container_context(
    interactor: ContainerInteractor,
    image_name: str,
    command: Optional[str] = None,
    auto_remove: bool = True,
    **kwargs: Any
):
    """Context manager for container lifecycle.

    Args:
        interactor: ContainerInteractor instance.
        image_name: Name of the image to use.
        command: Command to run in the container.
        auto_remove: Automatically remove container when done.
        **kwargs: Additional arguments for container creation.

    Yields:
        Container object.
    """
    container = None
    try:
        # Pull image if needed
        if not interactor.pull_image(image_name):
            raise RuntimeError(f"Failed to pull image: {image_name}")

        # Create container
        container = interactor.create_container(
            image_name=image_name,
            command=command,
            **kwargs
        )
        if not container:
            raise RuntimeError(f"Failed to create container from image: {image_name}")

        # Start container
        if not interactor.start_container(container):
            # Provide more detailed error information for common issues
            error_msg = f"Failed to start container: {container.id}"
            # Check if this is a permission issue
            if "permission denied" in error_msg.lower() or "oci permission denied" in error_msg.lower():
                error_msg += (
                    "\nThis appears to be a permission issue. Try these solutions:"
                    "\n1. Ensure your user is in the necessary groups (e.g., 'docker')"
                    "\n2. Enable lingering for your user: 'sudo loginctl enable-linger $(id -u)'"
                    "\n3. Check that Podman is properly configured for rootless operation"
                    "\n4. Ensure the container image is not corrupted"
                )
            raise RuntimeError(error_msg)

        yield container

    except Exception as e:
        logger.error(f"Error in container context: {e}")
        raise

    finally:
        if container:
            try:
                # Stop container
                interactor.stop_container(container)
                
                # Remove container if requested
                if auto_remove:
                    interactor.remove_container(container, force=True)
            except Exception as e:
                logger.error(f"Error cleaning up container: {e}")
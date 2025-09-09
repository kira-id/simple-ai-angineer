"""Advanced features for the kira engineer."""
import json
import time
from typing import Dict, Any, Optional, List
from pathlib import Path

from .main import ContainerInteractor, Container
from .utils import get_podman_url
from .exceptions import ContainerInteractorError


class AdvancedContainerInteractor(ContainerInteractor):
    """Advanced container interactor with additional features."""

    def __init__(self, podman_url: str = "unix:///run/user/1000/podman/podman.sock"):
        """Initialize the AdvancedContainerInteractor.
        
        Args:
            podman_url: The URL to the Podman service.
        """
        super().__init__(podman_url)
        self.execution_history: List[Dict[str, Any]] = []

    def execute_command_with_retry(
        self,
        container: Container,
        cmd: str,
        stdin: Optional[str] = None,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ) -> Dict[str, Any]:
        """Execute a command with retry logic.
        
        Args:
            container: Container object to execute command in.
            cmd: Command to execute.
            stdin: Optional input to send to the command.
            max_retries: Maximum number of retry attempts.
            retry_delay: Delay between retries in seconds.
            
        Returns:
            Dictionary with execution results and metadata.
        """
        attempt = 0
        result = {
            "command": cmd,
            "container_id": container.id,
            "attempts": 0,
            "success": False,
            "stdout": "",
            "stderr": "",
            "error": None,
            "timestamp": time.time()
        }
        
        while attempt < max_retries:
            attempt += 1
            result["attempts"] = attempt
            
            try:
                success, stdout, stderr = self.execute_command(container, cmd, stdin)
                result["success"] = success
                result["stdout"] = stdout
                result["stderr"] = stderr
                
                if success:
                    break  # Success, no need to retry
                    
                if attempt < max_retries:
                    time.sleep(retry_delay)
                    
            except Exception as e:
                result["error"] = str(e)
                if attempt < max_retries:
                    time.sleep(retry_delay)
        
        self.execution_history.append(result)
        return result

    def copy_file_to_container(
        self,
        container: Container,
        source_path: str,
        dest_path: str
    ) -> bool:
        """Copy a file into a container.
        
        Args:
            container: Container object to copy file to.
            source_path: Path to the source file on the host.
            dest_path: Path where the file should be placed in the container.
            
        Returns:
            True if successful, False otherwise.
        """
        try:
            # Read the source file
            with open(source_path, 'rb') as f:
                file_data = f.read()
            
            # Put the file in the container
            container.put_archive(
                path=str(Path(dest_path).parent),
                data=file_data
            )
            
            return True
        except Exception as e:
            print(f"Failed to copy file to container: {e}")
            return False

    def copy_file_from_container(
        self,
        container: Container,
        source_path: str,
        dest_path: str
    ) -> bool:
        """Copy a file from a container.
        
        Args:
            container: Container object to copy file from.
            source_path: Path to the source file in the container.
            dest_path: Path where the file should be placed on the host.
            
        Returns:
            True if successful, False otherwise.
        """
        try:
            # Get the file from the container
            response, info = container.get_archive(source_path)
            
            # Write the file to the destination
            with open(dest_path, 'wb') as f:
                for chunk in response:
                    f.write(chunk)
            
            return True
        except Exception as e:
            print(f"Failed to copy file from container: {e}")
            return False

    def get_container_stats(self, container: Container) -> Dict[str, Any]:
        """Get statistics for a container.
        
        Args:
            container: Container object to get stats for.
            
        Returns:
            Dictionary with container statistics.
        """
        try:
            stats = container.stats(stream=False)
            return stats[0] if isinstance(stats, list) and len(stats) > 0 else {}
        except Exception as e:
            print(f"Failed to get container stats: {e}")
            return {}

    def save_execution_history(self, filepath: str) -> bool:
        """Save the execution history to a JSON file.
        
        Args:
            filepath: Path to save the history to.
            
        Returns:
            True if successful, False otherwise.
        """
        try:
            with open(filepath, 'w') as f:
                json.dump(self.execution_history, f, indent=2)
            return True
        except Exception as e:
            print(f"Failed to save execution history: {e}")
            return False


def example_advanced_usage() -> int:
    """Example of advanced usage of the container interactor.
    
    Returns:
        Exit code.
    """
    print("=== Advanced Usage Example ===")
    
    # Create advanced interactor
    interactor = AdvancedContainerInteractor(podman_url=get_podman_url())
    
    # Connect to Podman
    if not interactor.connect():
        print("Failed to connect to Podman service")
        return 1
    
    try:
        # Create a temporary file to copy to the container
        test_file = Path("test_file.txt")
        test_file.write_text("This is a test file for container copy operations.")
        
        with interactor.container_context(interactor, "alpine:latest") as container:
            # Copy file to container
            print("Copying file to container...")
            if interactor.copy_file_to_container(container, str(test_file), "/tmp/test_file.txt"):
                print("File copied successfully")
            else:
                print("Failed to copy file to container")
                return 1
            
            # Execute command with retry
            print("\nExecuting command with retry...")
            result = interactor.execute_command_with_retry(
                container,
                "cat /tmp/test_file.txt",
                max_retries=3,
                retry_delay=0.5
            )
            
            if result["success"]:
                print(f"Command succeeded after {result['attempts']} attempts")
                print(f"Output: {result['stdout']}")
            else:
                print(f"Command failed after {result['attempts']} attempts")
                print(f"Error: {result['stderr'] or result['error']}")
                return 1
            
            # Get container stats
            print("\nGetting container stats...")
            stats = interactor.get_container_stats(container)
            if stats:
                print(f"Container stats retrieved (keys: {list(stats.keys())})")
            else:
                print("Failed to get container stats")
            
            # Clean up test file
            test_file.unlink(missing_ok=True)
            
            return 0
            
    except ContainerInteractorError as e:
        print(f"Container interaction error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        # Save execution history
        if interactor.execution_history:
            interactor.save_execution_history("execution_history.json")
            print("\nExecution history saved to execution_history.json")
        
        interactor.disconnect()


if __name__ == "__main__":
    exit_code = example_advanced_usage()
    exit(exit_code)
"""Examples of how to use the kira engineer."""
import sys
from typing import List

from .main import ContainerInteractor, container_context
from .utils import get_podman_url
from .exceptions import ContainerInteractorError


def example_simple_command() -> int:
    """Example: Run a simple command in a container.
    
    Returns:
        Exit code.
    """
    print("=== Example: Running a simple command ===")
    
    # Create interactor
    interactor = ContainerInteractor(podman_url=get_podman_url())
    
    # Connect to Podman
    if not interactor.connect():
        print("Failed to connect to Podman service")
        return 1
    
    try:
        # Use context manager for automatic cleanup
        with container_context(interactor, "alpine:latest") as container:
            # Execute a simple command
            success, stdout, stderr = interactor.execute_command(container, "echo 'Hello from Podman!'")
            
            if success:
                print(f"Command output: {stdout.strip()}")
                return 0
            else:
                print(f"Command failed with error: {stderr}")
                return 1
    except ContainerInteractorError as e:
        print(f"Container interaction error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        interactor.disconnect()


def example_multiple_commands() -> int:
    """Example: Run multiple commands in a container.
    
    Returns:
        Exit code.
    """
    print("\n=== Example: Running multiple commands ===")
    
    # Create interactor
    interactor = ContainerInteractor(podman_url=get_podman_url())
    
    # Connect to Podman
    if not interactor.connect():
        print("Failed to connect to Podman service")
        return 1
    
    try:
        # Use context manager for automatic cleanup
        with container_context(interactor, "alpine:latest") as container:
            # List of commands to execute
            commands = [
                "echo 'Command 1: Date'",
                "date",
                "echo 'Command 2: Working directory'",
                "pwd",
                "echo 'Command 3: List files'",
                "ls -la"
            ]
            
            # Execute each command
            for cmd in commands:
                print(f"\nExecuting: {cmd}")
                success, stdout, stderr = interactor.execute_command(container, cmd)
                
                if success:
                    if stdout.strip():
                        print(f"Output:\n{stdout}")
                else:
                    print(f"Command failed with error: {stderr}")
                    
            return 0
    except ContainerInteractorError as e:
        print(f"Container interaction error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        interactor.disconnect()


def example_send_stdin() -> int:
    """Example: Send input to a command in a container.
    
    Returns:
        Exit code.
    """
    print("\n=== Example: Sending input to a command ===")
    
    # Create interactor
    interactor = ContainerInteractor(podman_url=get_podman_url())
    
    # Connect to Podman
    if not interactor.connect():
        print("Failed to connect to Podman service")
        return 1
    
    try:
        # Use context manager for automatic cleanup
        with container_context(interactor, "alpine:latest") as container:
            # Send input to a command that reads from stdin
            cmd = "cat"
            stdin_data = "Hello, Podman!\nThis is input sent to the command."
            
            print(f"Sending input to command '{cmd}':\n{stdin_data}")
            success, stdout, stderr = interactor.execute_command(container, cmd, stdin_data)
            
            if success:
                print(f"Command output:\n{stdout}")
                return 0
            else:
                print(f"Command failed with error: {stderr}")
                return 1
    except ContainerInteractorError as e:
        print(f"Container interaction error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        interactor.disconnect()


def example_interactive_session() -> int:
    """Example: Start an interactive session with a container.
    
    Returns:
        Exit code.
    """
    print("\n=== Example: Interactive session ===")
    
    # Create interactor
    interactor = ContainerInteractor(podman_url=get_podman_url())
    
    # Connect to Podman
    if not interactor.connect():
        print("Failed to connect to Podman service")
        return 1
    
    try:
        # Use context manager for automatic cleanup
        with container_context(interactor, "alpine:latest", command="/bin/sh") as container:
            # Start interactive session
            print("Starting interactive session. Type 'exit' to end.")
            success, stdout, stderr = interactor.interact_with_container(container, "/bin/sh")
            
            if stdout:
                print(f"Session output:\n{stdout}")
            if stderr:
                print(f"Session errors:\n{stderr}", file=sys.stderr)
                
            return 0 if success else 1
    except ContainerInteractorError as e:
        print(f"Container interaction error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        interactor.disconnect()


def run_all_examples() -> List[int]:
    """Run all examples and return their exit codes.
    
    Returns:
        List of exit codes for each example.
    """
    results = []
    
    # Run each example
    results.append(example_simple_command())
    results.append(example_multiple_commands())
    results.append(example_send_stdin())
    # Note: Interactive example is commented out as it requires user input
    # results.append(example_interactive_session())
    
    return results


if __name__ == "__main__":
    # Run all examples
    exit_codes = run_all_examples()
    
    # Print summary
    print(f"\n=== Summary ===")
    print(f"Ran {len(exit_codes)} examples")
    print(f"Successful: {exit_codes.count(0)}")
    print(f"Failed: {len(exit_codes) - exit_codes.count(0)}")
    
    # Exit with failure if any examples failed
    sys.exit(0 if all(code == 0 for code in exit_codes) else 1)
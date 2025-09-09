"""Command line interface for the kira engineer."""
import argparse
import logging
import sys
from typing import List, Optional

from .main import ContainerInteractor, container_context
from .utils import get_podman_url, setup_logging, validate_image_name
from .exceptions import ContainerInteractorError


def main(argv: Optional[List[str]] = None) -> int:
    """Main entry point for the CLI.
    
    Args:
        argv: Command line arguments.
        
    Returns:
        Exit code (0 for success, non-zero for error).
    """
    if argv is None:
        argv = sys.argv[1:]
        
    parser = argparse.ArgumentParser(
        description="Interact with Podman containers",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Run a simple command in an alpine container
  kira-engineer --image alpine:latest --command "echo Hello World"
  
  # Start an interactive shell in an ubuntu container
  kira-engineer --image ubuntu:latest --interactive
  
  # Run multiple commands in a python container
  kira-engineer --image python:3.9 --commands "python --version" "pip list"
        """
    )
    
    parser.add_argument(
        "--image",
        "-i",
        required=True,
        help="Container image to use (e.g., alpine:latest)"
    )
    
    parser.add_argument(
        "--command",
        "-c",
        help="Single command to execute in the container"
    )
    
    parser.add_argument(
        "--commands",
        nargs="+",
        help="Multiple commands to execute in the container"
    )
    
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Start an interactive session with the container"
    )
    
    parser.add_argument(
        "--podman-url",
        default=get_podman_url(),
        help="Podman service URL (default: auto-detected)"
    )
    
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--no-auto-remove",
        action="store_true",
        help="Don't automatically remove container after execution"
    )
    
    args = parser.parse_args(argv)
    
    # Set up logging
    setup_logging(logging.DEBUG if args.verbose else logging.INFO)
    
    # Validate image name
    if not validate_image_name(args.image):
        print(f"Invalid image name: {args.image}")
        return 1
    
    # Validate command arguments
    if sum([bool(args.command), bool(args.commands), args.interactive]) > 1:
        print("Error: Only one of --command, --commands, or --interactive can be specified")
        return 1
    
    if not any([args.command, args.commands, args.interactive]):
        print("Error: One of --command, --commands, or --interactive must be specified")
        return 1
    
    # Create interactor
    interactor = ContainerInteractor(podman_url=args.podman_url)
    
    # Connect to Podman
    if not interactor.connect():
        print("Failed to connect to Podman service")
        return 1
    
    try:
        # Execute based on mode
        if args.interactive:
            return_code = _run_interactive_session(interactor, args.image, not args.no_auto_remove)
        elif args.command:
            return_code = _run_single_command(interactor, args.image, args.command, not args.no_auto_remove)
        else:  # args.commands
            return_code = _run_multiple_commands(interactor, args.image, args.commands, not args.no_auto_remove)
            
        return return_code
    except ContainerInteractorError as e:
        print(f"Container interaction error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1
    finally:
        interactor.disconnect()


def _run_interactive_session(
    interactor: ContainerInteractor,
    image_name: str,
    auto_remove: bool
) -> int:
    """Run an interactive session with a container.
    
    Args:
        interactor: ContainerInteractor instance.
        image_name: Name of the image to use.
        auto_remove: Whether to automatically remove the container.
        
    Returns:
        Exit code.
    """
    print(f"Starting interactive session with {image_name}")
    
    try:
        with container_context(interactor, image_name, auto_remove=auto_remove) as container:
            success, stdout, stderr = interactor.interact_with_container(container)
            
            if stdout:
                print(stdout)
            if stderr:
                print(stderr, file=sys.stderr)
                
            return 0 if success else 1
    except Exception as e:
        print(f"Error in interactive session: {e}")
        return 1


def _run_single_command(
    interactor: ContainerInteractor,
    image_name: str,
    command: str,
    auto_remove: bool
) -> int:
    """Run a single command in a container.
    
    Args:
        interactor: ContainerInteractor instance.
        image_name: Name of the image to use.
        command: Command to execute.
        auto_remove: Whether to automatically remove the container.
        
    Returns:
        Exit code.
    """
    print(f"Running command '{command}' in {image_name}")
    
    try:
        with container_context(interactor, image_name, auto_remove=auto_remove) as container:
            success, stdout, stderr = interactor.execute_command(container, command)
            
            if stdout:
                print(stdout)
            if stderr:
                print(stderr, file=sys.stderr)
                
            return 0 if success else 1
    except Exception as e:
        print(f"Error executing command: {e}")
        return 1


def _run_multiple_commands(
    interactor: ContainerInteractor,
    image_name: str,
    commands: List[str],
    auto_remove: bool
) -> int:
    """Run multiple commands in a container.
    
    Args:
        interactor: ContainerInteractor instance.
        image_name: Name of the image to use.
        commands: List of commands to execute.
        auto_remove: Whether to automatically remove the container.
        
    Returns:
        Exit code.
    """
    print(f"Running {len(commands)} commands in {image_name}")
    
    try:
        with container_context(interactor, image_name, auto_remove=auto_remove) as container:
            all_success = True
            
            for i, command in enumerate(commands):
                print(f"\n[{i+1}/{len(commands)}] Executing: {command}")
                success, stdout, stderr = interactor.execute_command(container, command)
                
                if stdout:
                    print(stdout)
                if stderr:
                    print(stderr, file=sys.stderr)
                    
                if not success:
                    all_success = False
                    
            return 0 if all_success else 1
    except Exception as e:
        print(f"Error executing commands: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
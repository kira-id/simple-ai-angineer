#!/usr/bin/env python3
"""
Demo script showing how to use the kira engineer.

This script demonstrates:
1. Starting a podman container
2. Interacting with it via stdin and stdout
3. Properly closing the container
"""

import sys
import time
from kira_engineer import ContainerInteractor, container_context


def main():
    """Main function to demonstrate container interaction."""
    print("Kira Engineer Demo")
    print("=" * 40)
    
    # Create interactor
    interactor = ContainerInteractor()
    
    # Connect to Podman
    print("Connecting to Podman service...")
    if not interactor.connect():
        print("Failed to connect to Podman service")
        return 1
    
    try:
        print("Starting container with alpine:latest...")
        
        # Use context manager for automatic cleanup
        # Add additional parameters that might help with rootless containers
        with container_context(
            interactor, 
            "alpine:latest",
            tty=True,
            stdin_open=True,
            detach=False
        ) as container:
            print(f"Container started successfully: {container.id[:12]}")
            
            # Execute some commands
            commands = [
                ("echo 'Hello from Podman container!'", "Simple echo command"),
                ("date", "Get current date"),
                ("ls -la /", "List root directory"),
                ("cat /etc/os-release", "Show OS information")
            ]
            
            for cmd, description in commands:
                print(f"\nExecuting: {description}")
                print(f"Command: {cmd}")
                
                success, stdout, stderr = interactor.execute_command(container, cmd)
                
                if success:
                    print("Output:")
                    print(stdout)
                else:
                    print("Error:")
                    print(stderr)
                
                # Small delay between commands
                time.sleep(0.5)
            
            # Example of sending input to a command
            print("\nSending input to 'cat' command:")
            success, stdout, stderr = interactor.execute_command(
                container, 
                "cat", 
                "This is input sent to the cat command!\nIt should be echoed back.\n"
            )
            
            if success:
                print("Output:")
                print(stdout)
            else:
                print("Error:")
                print(stderr)
        
        print("\nContainer automatically stopped and removed.")
        
    except Exception as e:
        print(f"Error during container interaction: {e}")
        return 1
    finally:
        # Disconnect from Podman
        interactor.disconnect()
        print("Disconnected from Podman service.")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
#!/usr/bin/env python3
"""Simple test script to try creating and starting a container with the Podman Python API."""

import sys
from podman import PodmanClient

def main():
    print("Testing Podman Python API directly...")
    
    # Connect to Podman
    client = PodmanClient(base_url="unix:///run/user/1000/podman/podman.sock")
    
    try:
        # Test connection
        version = client.version()
        print(f"Connected to Podman version: {version['Version']}")
        
        # Pull image
        print("Pulling alpine:latest...")
        client.images.pull("alpine:latest")
        print("Image pulled successfully")
        
        # Create container with various configurations
        print("Creating container...")
        container = client.containers.create(
            image="alpine:latest",
            command=["echo", "Hello from container"],  # Use list instead of string
            tty=False,  # Match command line settings
            stdin_open=False,  # Match command line settings
            detach=False
        )
        print(f"Container created with ID: {container.id}")
        
        # Start container
        print("Starting container...")
        container.start()
        print("Container started successfully")
        
        # Wait for container to finish
        print("Waiting for container to finish...")
        result = container.wait()
        print(f"Container finished with exit code: {result}")
        
        # Get logs
        logs = container.logs()
        print("Container output:")
        for line in logs:
            print(line.decode('utf-8').strip())
        
        # Remove container
        print("Removing container...")
        container.remove()
        print("Container removed successfully")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    finally:
        client.close()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
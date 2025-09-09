#!/usr/bin/env python3
"""Script to test running container directly with API."""

import sys
from podman import PodmanClient

def main():
    print("Testing Podman Python API run method...")
    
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
        
        # Run container directly (like podman run)
        print("Running container directly...")
        container = client.containers.run(
            image="alpine:latest",
            command=["echo", "Hello from container"],
            detach=False,
            remove=True,  # Auto-remove after running
            stdout=True,
            stderr=True
        )
        
        print("Container output:")
        if hasattr(container, 'logs'):
            # If container object is returned, get logs
            logs = container.logs()
            for line in logs:
                print(line.decode('utf-8').strip())
        else:
            # If string is returned (container ID), it might be different
            print(f"Container result: {container}")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    finally:
        client.close()
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
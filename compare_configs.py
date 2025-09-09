#!/usr/bin/env python3
"""Script to compare container configurations."""

import subprocess
import json

def main():
    # Create container with command line
    print("Creating container with command line...")
    result = subprocess.run(["podman", "create", "alpine:latest", "echo", "Hello from container"], 
                          capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error creating container: {result.stderr}")
        return 1
    
    container_id = result.stdout.strip()
    print(f"Created container: {container_id}")
    
    # Inspect the container
    print("Inspecting container...")
    result = subprocess.run(["podman", "inspect", container_id], 
                          capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error inspecting container: {result.stderr}")
        return 1
    
    # Parse and save the configuration
    inspect_data = json.loads(result.stdout)
    with open("cli_container_config.json", "w") as f:
        json.dump(inspect_data[0]["Config"], f, indent=2)
    
    print("CLI container configuration saved to cli_container_config.json")
    
    # Clean up
    subprocess.run(["podman", "rm", container_id], capture_output=True)
    print("Cleaned up container")
    
    return 0

if __name__ == "__main__":
    exit(main())
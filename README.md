# Kira Engineer

A robust Python library for interacting with Podman containers. This library provides a simple and reliable way to start containers, interact with them via stdin/stdout, and properly clean up resources.

## Features

- Robust connection handling to Podman service
- Container lifecycle management (create, start, stop, remove)
- Execute commands in containers with stdin/stdout support
- Context manager for automatic resource cleanup
- Retry mechanisms for unreliable operations
- File transfer to/from containers
- Container statistics collection
- Comprehensive error handling and logging
- Command-line interface for quick operations

## Installation

First, ensure you have Podman installed and running on your system.

```bash
# Clone the repository
git clone <repository-url>
cd kira-engineer

# Install the package
pip install -e .
```

Or install directly from source:

```bash
pip install .
```

## Usage

### As a Library

```python
from kira_engineer import ContainerInteractor, container_context

# Create interactor
interactor = ContainerInteractor()

# Connect to Podman
if interactor.connect():
    # Use context manager for automatic cleanup
    with container_context(interactor, "alpine:latest") as container:
        # Execute a command
        success, stdout, stderr = interactor.execute_command(container, "echo 'Hello from Podman!'")
        if success:
            print(stdout)
    
    # Disconnect
    interactor.disconnect()
```

### Command Line Interface

```bash
# Run a simple command in an alpine container
kira-engineer --image alpine:latest --command "echo Hello World"

# Start an interactive shell in an ubuntu container
kira-engineer --image ubuntu:latest --interactive

# Run multiple commands in a python container
kira-engineer --image python:3.9 --commands "python --version" "pip list"
```

### Advanced Features

The library also includes advanced features in the `advanced` module:

```python
from kira_engineer.advanced import AdvancedContainerInteractor

interactor = AdvancedContainerInteractor()
if interactor.connect():
    with container_context(interactor, "alpine:latest") as container:
        # Execute command with retry logic
        result = interactor.execute_command_with_retry(
            container,
            "cat /tmp/test_file.txt",
            max_retries=3,
            retry_delay=0.5
        )
        
        # Copy files to/from container
        interactor.copy_file_to_container(container, "local_file.txt", "/tmp/container_file.txt")
        interactor.copy_file_from_container(container, "/tmp/container_file.txt", "local_copy.txt")
```

## Requirements

- Python 3.8 or higher
- Podman service running
- podman-python library

## Configuration

The library will automatically detect the Podman socket URL, but you can also specify it:

1. Environment variable: `PODMAN_URL`
2. Direct parameter to `ContainerInteractor`

Common socket locations:
- User socket: `unix:///run/user/{uid}/podman/podman.sock`
- System socket: `unix:///run/podman/podman.sock`

## Examples

See the `examples.py` file for more detailed usage examples.

## Development

To install development dependencies:

```bash
pip install -e ".[dev]"
```

### Running Tests

```bash
pytest
```

### Code Formatting

```bash
black .
flake8
```

## License

MIT License. See LICENSE file for details.
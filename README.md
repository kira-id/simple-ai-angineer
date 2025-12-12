# Simple AI Engineer: Podman Container Automation Library

A Python library that simplifies Podman container management through a clean API and CLI interface, specifically designed for automated testing, CI/CD pipelines, and development environments. The library provides automatic lifecycle management, command execution with error handling, and file transfer capabilities between host and containers.

## Why This Repository

This repository addresses common pain points in Podman container management by providing:

- **Clean Python API** for programmatic container control with minimal boilerplate
- **CLI tool** (`kira-engineer`) for quick container operations
- **Automatic context managers** for container lifecycle (create/start/stop/remove)
- **File transfer utilities** between host and containers
- **Command execution** with built-in error handling and return value processing

## Background

While Podman offers powerful container management capabilities, its Python API often requires significant boilerplate for common tasks. This library provides a higher-level abstraction that:

- Automatically handles connection management to Podman via socket
- Manages complete container lifecycle with context managers
- Executes commands with proper error handling and return value processing
- Supports both simple and advanced use cases through a consistent interface

## Use Cases

The library is particularly useful for:

- **Automated Testing**: Run tests in isolated containers with automatic cleanup
- **CI/CD Pipelines**: Integrate containerized build steps with minimal setup
- **Development Environments**: Quickly spin up disposable containers for testing
- **Data Processing**: Execute containerized processing tasks with file I/O
- **File Operations**: Transfer files between host and containers seamlessly

## Quick Start

### Run a command in a container

```bash
kira-engineer --image alpine:latest --command "echo Hello World"
```

### Start an interactive shell session

```bash
kira-engineer --image ubuntu:latest --interactive
```

## Installation

### Prerequisites

- Python 3.8+
- Podman 4.0+ installed and running
- Podman socket accessible (user or system)

### Install from source

```bash
git clone https://github.com/yourusername/simple-ai-engineer.git
cd simple-ai-engineer
pip install -e .
```

### Install directly

```bash
pip install .
```

## Usage

### Python API

```python
from kira_engineer import ContainerInteractor, container_context

# Basic usage example
interactor = ContainerInteractor()
if interactor.connect():
    with container_context(interactor, "alpine:latest") as container:
        success, stdout, stderr = interactor.execute_command(
            container, "echo 'Hello from Podman!'"
        )
        if success:
            print(stdout)
    interactor.disconnect()
```

### Advanced Features

The library includes an advanced interactor with additional capabilities:

```python
from kira_engineer.advanced import AdvancedContainerInteractor

interactor = AdvancedContainerInteractor()
if interactor.connect():
    with container_context(interactor, "alpine:latest") as container:
        # Execute with automatic retries
        result = interactor.execute_command_with_retry(
            container,
            "cat /tmp/test_file.txt",
            max_retries=3,
            retry_delay=0.5
        )

        # File transfer operations
        interactor.copy_file_to_container(
            container, "local_file.txt", "/tmp/container_file.txt"
        )
        interactor.copy_file_from_container(
            container, "/tmp/container_file.txt", "local_copy.txt"
        )
```

## Configuration

### Podman Socket Configuration

The library automatically detects the Podman socket URL. You can override this behavior:

1. **Environment variable**: `export PODMAN_URL=unix:///run/podman/podman.sock`
2. **Constructor parameter**: `ContainerInteractor(podman_url="your-custom-url")`

Common socket locations:
- User socket: `unix:///run/user/{uid}/podman/podman.sock`
- System socket: `unix:///run/podman/podman.sock`

## Development Progress

The library is currently in alpha stage with these implemented features:

- Core container lifecycle management (create/start/stop/remove)
- Command execution with error handling and return value processing
- File transfer utilities between host and containers
- Context managers for automatic resource cleanup
- Basic CLI interface for common operations

Future development will focus on:
- Expanded error recovery mechanisms
- Performance optimizations
- Additional utility functions for common container operations

## Limitations

This repository currently does not address:

- **Kubernetes Integration**: No support for Kubernetes pod management
- **Multi-Container Orchestration**: No built-in container coordination
- **Extensive Error Recovery**: Basic error handling only
- **Windows Support**: Primarily tested on Linux/WSL environments

## Development

### Setup

```bash
pip install -e ".[dev]"
```

### Testing

```bash
pytest
```

### Formatting

```bash
black .
flake8
```

## Troubleshooting

Common issues and solutions:

- **Connection errors**: Verify Podman service is running and socket is accessible
- **Permission issues**: Check socket permissions or use `sudo`
- **Missing images**: Pull images manually with `podman pull image:tag`

## Contributing

Contributions are welcome! To contribute:

1. Open an issue to discuss proposed changes
2. Submit pull requests with accompanying tests
3. Follow the existing code style and conventions

## License

This project is licensed under the Apache License 2.0 - see [LICENSE](LICENSE) for details.

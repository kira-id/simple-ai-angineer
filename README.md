# Simple AI Engineer: Python Library for Podman Container Automation

A Python library that simplifies Podman container management with a clean API and CLI. Automate container lifecycle, execute commands, and handle file transfers with minimal boilerplate.

## Why This Repository

This repository provides a focused Python library for Podman container automation. It eliminates repetitive container management code by offering:
- **Clean Python API** for programmatic container control
- **CLI tool** (`kira-engineer`) for quick container operations
- **Context managers** for automatic container cleanup
- **File transfer utilities** between host and containers
- **Command execution** with retry logic

## Background

Podman offers powerful container management, but its Python API requires significant boilerplate for common tasks. This library provides a higher-level abstraction that:
- Handles connection management automatically
- Manages container lifecycle (create/start/stop/remove)
- Executes commands with proper error handling
- Supports both simple and advanced use cases

## Use Cases

- **Automated Testing**: Run tests in isolated containers with automatic cleanup
- **CI/CD Pipelines**: Integrate containerized build steps
- **Development Environments**: Quickly spin up disposable containers
- **Data Processing**: Execute containerized processing tasks
- **File Operations**: Transfer files between host and containers

## Quick Start

### Run a command in a container

```bash
kira-engineer --image alpine:latest --command "echo Hello World"
```

### Start an interactive shell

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

# Basic usage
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

```python
from kira_engineer.advanced import AdvancedContainerInteractor

interactor = AdvancedContainerInteractor()
if interactor.connect():
    with container_context(interactor, "alpine:latest") as container:
        # Execute with retries
        result = interactor.execute_command_with_retry(
            container,
            "cat /tmp/test_file.txt",
            max_retries=3,
            retry_delay=0.5
        )

        # Copy files
        interactor.copy_file_to_container(
            container, "local_file.txt", "/tmp/container_file.txt"
        )
        interactor.copy_file_from_container(
            container, "/tmp/container_file.txt", "local_copy.txt"
        )
```

## Configuration

### Podman Socket Configuration

The library auto-detects the Podman socket URL. You can override it:

1. **Environment variable**: `export PODMAN_URL=unix:///run/podman/podman.sock`
2. **Parameter**: `ContainerInteractor(podman_url="your-custom-url")`

Common socket locations:
- User socket: `unix:///run/user/{uid}/podman/podman.sock`
- System socket: `unix:///run/podman/podman.sock`

## Development Progress

The library is in alpha stage with these implemented features:
- Core container lifecycle management
- Command execution with error handling
- File transfer utilities
- Context managers for resource cleanup
- Basic CLI interface

Future development focuses on:
- Expanded error recovery mechanisms
- Performance optimizations
- Additional utility functions

## What This Repository Not Yet Solved

- **Kubernetes Integration**: No Kubernetes pod management
- **Multi-Container Orchestration**: No built-in container coordination
- **Extensive Error Recovery**: Basic error handling only
- **Windows Support**: Primarily tested on Linux/WSL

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

- **Connection errors**: Verify Podman service is running and socket is accessible
- **Permission issues**: Check socket permissions or use `sudo`
- **Missing images**: Pull images manually with `podman pull image:tag`

## Contributing

Contributions are welcome! Please:
1. Open an issue to discuss changes
2. Submit pull requests with tests
3. Follow existing code style

## License

Apache License 2.0 - see [LICENSE](LICENSE) for details.

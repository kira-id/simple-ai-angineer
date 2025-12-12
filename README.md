# Simple AI Engineer: Podman Container Automation for Python

**A Python library for reliable Podman container automation**

Simple AI Engineer simplifies running, managing, and interacting with Podman containers from Python. It handles connection setup, container lifecycle, command execution, and cleanup—so you can focus on your tasks instead of container plumbing.

## Why This Repository

This repository provides a robust Python library for interacting with Podman containers. It is designed to simplify the process of managing container lifecycles, executing commands, and handling file transfers. The library includes a CLI for quick operations and a Python API for more complex interactions.

## Background

Podman is a powerful tool for managing containers, but interacting with it programmatically can be complex. This library abstracts away the low-level details, providing a clean and intuitive interface for common container operations. It is particularly useful for developers who need to automate container management tasks or integrate container operations into their applications.

## Use Cases

- **Automated Testing**: Run tests in isolated container environments.
- **CI/CD Pipelines**: Integrate container operations into your build and deployment processes.
- **Development Environments**: Quickly spin up and manage development containers.
- **Data Processing**: Execute data processing tasks in containerized environments.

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
- Podman service running
- Podman socket accessible (user or system)

### Install from source

```bash
git clone <repository-url>
cd simple-ai-engineer
pip install -e .
```

Or install directly:

```bash
pip install .
```

## Usage

### Python API

```python
from kira_engineer import ContainerInteractor, container_context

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

### Advanced features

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

### Podman socket

The library auto-detects the Podman socket URL. You can override it:

1. **Environment variable**: `export PODMAN_URL=unix:///run/podman/podman.sock`
2. **Parameter**: `ContainerInteractor(podman_url="your-url")`

Common socket locations:
- User socket: `unix:///run/user/{uid}/podman/podman.sock`
- System socket: `unix:///run/podman/podman.sock`

## Development Progress

The library is currently in an alpha stage, with core functionality implemented and tested. Future development will focus on expanding the feature set, improving error handling, and enhancing performance.

## What This Repository Not Yet Solved

- **Kubernetes Integration**: Currently, the library does not support Kubernetes integration.
- **Multi-Container Orchestration**: Advanced orchestration features for managing multiple containers are not yet implemented.
- **Extensive Error Recovery**: While basic error handling is in place, more robust recovery mechanisms are needed for production environments.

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

- **Connection errors**: Ensure Podman service is running and socket is accessible
- **Permission issues**: Check socket permissions or use `sudo`
- **Missing images**: Pull images manually with `podman pull image:tag`

## Contributing

Contributions welcome! Open an issue or submit a pull request.

## License

Apache License 2.0 – see [LICENSE](LICENSE) for details.

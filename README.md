# Kira Engineer

**A Python library for reliable Podman container automation**

Kira Engineer simplifies running, managing, and interacting with Podman containers from Python. It handles connection setup, container lifecycle, command execution, and cleanup—so you can focus on your tasks instead of container plumbing.

## Features

- **Container lifecycle**: Create, start, stop, and remove containers programmatically
- **Command execution**: Run commands inside containers with stdin/stdout support
- **Automatic cleanup**: Context manager for safe resource handling
- **Retry logic**: Built-in retries for unreliable operations
- **File transfer**: Copy files to/from containers
- **Stats & monitoring**: Collect container metrics
- **CLI included**: Quick operations without writing code
- **Error handling**: Clear exceptions and logging

## Installation

### Prerequisites

- Python 3.8+
- Podman service running
- Podman socket accessible (user or system)

### Install from source

```bash
git clone <repository-url>
cd kira-engineer
pip install -e .
```

Or install directly:

```bash
pip install .
```

## Quick Start

### Run a command in a container

```bash
kira-engineer --image alpine:latest --command "echo Hello World"
```

### Start an interactive shell

```bash
kira-engineer --image ubuntu:latest --interactive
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

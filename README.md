# Kira Engineer

**A Python library for reliable Podman container automation**

Kira Engineer simplifies running, managing, and interacting with Podman containers from Python. It handles connection setup, container lifecycle, command execution, and cleanup—so you can focus on your workflow.

## Features

- **Robust container management**: Create, start, stop, and remove containers with automatic cleanup
- **Command execution**: Run commands inside containers with stdin/stdout support
- **Context manager**: Automatic resource cleanup with `container_context`
- **Retry logic**: Built-in retries for unreliable operations
- **File transfer**: Copy files to/from containers
- **Statistics**: Collect container metrics
- **CLI included**: Quick operations without writing Python code
- **Comprehensive logging**: Debug issues with detailed logs

## Installation

### Prerequisites

- Python 3.8+
- Podman service running
- Podman socket accessible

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

# Initialize and connect
interactor = ContainerInteractor()
interactor.connect()

# Run commands in a container
with container_context(interactor, "alpine:latest") as container:
    success, stdout, stderr = interactor.execute_command(
        container,
        "echo 'Hello from Podman!'"
    )
    print(stdout)

# Disconnect when done
interactor.disconnect()
```

### Advanced features

```python
from kira_engineer.advanced import AdvancedContainerInteractor

interactor = AdvancedContainerInteractor()
interactor.connect()

with container_context(interactor, "alpine:latest") as container:
    # Execute with retries
    result = interactor.execute_command_with_retry(
        container,
        "cat /tmp/test_file.txt",
        max_retries=3,
        retry_delay=0.5
    )

    # Copy files
    interactor.copy_file_to_container("local_file.txt", "/tmp/container_file.txt")
    interactor.copy_file_from_container("/tmp/container_file.txt", "local_copy.txt")

interactor.disconnect()
```

## Configuration

### Podman socket

The library auto-detects the Podman socket URL. You can override it:

1. **Environment variable**:
   ```bash
   export PODMAN_URL="unix:///run/podman/podman.sock"
   ```

2. **Direct parameter**:
   ```python
   interactor = ContainerInteractor(podman_url="unix:///run/podman/podman.sock")
   ```

Common socket locations:
- User socket: `unix:///run/user/{uid}/podman/podman.sock`
- System socket: `unix:///run/podman/podman.sock`

## Development

### Setup

```bash
pip install -e ".[dev]"
```

### Run tests

```bash
pytest
```

### Format code

```bash
black .
flake8
```

## Troubleshooting

- **Connection issues**: Ensure Podman service is running and the socket is accessible
- **Permission errors**: Check socket permissions or run as root
- **Debug logs**: Enable verbose logging with `setup_logging(logging.DEBUG)`

## Contributing

Contributions are welcome! Please open an issue or submit a pull request.

## License

Apache License 2.0. See [LICENSE](LICENSE) for details.

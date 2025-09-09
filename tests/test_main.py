"""Tests for the kira engineer."""
import unittest
from unittest.mock import Mock, patch, MagicMock

# Import our modules
from src.kira_engineer.main import ContainerInteractor
from src.kira_engineer.utils import get_podman_url, validate_image_name
from src.kira_engineer.exceptions import ContainerInteractorError


class TestContainerInteractor(unittest.TestCase):
    """Test cases for ContainerInteractor class."""

    def setUp(self):
        """Set up test fixtures."""
        self.interactor = ContainerInteractor()

    def test_init(self):
        """Test ContainerInteractor initialization."""
        self.assertEqual(
            self.interactor.podman_url,
            "unix:///run/user/1000/podman/podman.sock"
        )
        self.assertIsNone(self.interactor.client)

    @patch('src.kira_engineer.main.PodmanClient')
    def test_connect_success(self, mock_podman_client):
        """Test successful connection to Podman service."""
        # Setup mock
        mock_client = Mock()
        mock_podman_client.return_value = mock_client
        mock_client.version.return_value = {"Version": "4.0.0"}

        # Test connection
        result = self.interactor.connect()

        # Assertions
        self.assertTrue(result)
        self.assertEqual(self.interactor.client, mock_client)
        mock_podman_client.assert_called_once_with(
            base_url="unix:///run/user/1000/podman/podman.sock"
        )
        mock_client.version.assert_called_once()

    @patch('src.kira_engineer.main.PodmanClient')
    def test_connect_failure(self, mock_podman_client):
        """Test failed connection to Podman service."""
        # Setup mock to raise exception
        mock_podman_client.side_effect = Exception("Connection failed")

        # Test connection
        result = self.interactor.connect()

        # Assertions
        self.assertFalse(result)
        self.assertIsNone(self.interactor.client)

    def test_disconnect_without_client(self):
        """Test disconnect when no client exists."""
        # This should not raise an exception
        self.interactor.disconnect()
        self.assertIsNone(self.interactor.client)

    @patch('src.kira_engineer.main.PodmanClient')
    def test_disconnect_with_client(self, mock_podman_client):
        """Test disconnect when client exists."""
        # Setup
        mock_client = Mock()
        mock_podman_client.return_value = mock_client
        self.interactor.connect()

        # Test disconnect
        self.interactor.disconnect()

        # Assertions
        mock_client.close.assert_called_once()


class TestUtilities(unittest.TestCase):
    """Test cases for utility functions."""

    @patch('src.kira_engineer.utils.os.environ.get')
    @patch('src.kira_engineer.utils.os.path.exists')
    @patch('src.kira_engineer.utils.os.getuid')
    def test_get_podman_url_from_env(self, mock_getuid, mock_exists, mock_environ_get):
        """Test getting Podman URL from environment variable."""
        # Setup
        mock_environ_get.return_value = "unix:///custom/podman.sock"

        # Test
        url = get_podman_url()

        # Assertions
        self.assertEqual(url, "unix:///custom/podman.sock")
        mock_environ_get.assert_called_once_with("PODMAN_URL")

    def test_validate_image_name(self):
        """Test image name validation."""
        # Valid cases
        self.assertTrue(validate_image_name("alpine:latest"))
        self.assertTrue(validate_image_name("docker.io/library/alpine"))
        self.assertTrue(validate_image_name("myregistry.com/myimage:tag"))
        self.assertTrue(validate_image_name("python"))

        # Invalid cases
        self.assertFalse(validate_image_name(""))
        self.assertFalse(validate_image_name(None))


if __name__ == '__main__':
    unittest.main()
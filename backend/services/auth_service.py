"""Authentication and Activation Service"""

import hashlib
import json
import os
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any
import platform
import socket

from app.config import settings
from utils.logger import logger


class ActivationService:
    """
    Application activation and licensing service
    
    Supports:
    - Machine fingerprint generation
    - Activation code validation
    - Offline activation file support
    - License expiration tracking
    """

    ACTIVATION_FILE = "activation.json"
    FINGERPRINT_FILE = "fingerprint.dat"

    def __init__(self):
        """Initialize activation service"""
        logger.info("Initializing ActivationService")
        self.data_dir = settings.data_dir
        self.activation_file_path = self.data_dir / self.ACTIVATION_FILE
        self.fingerprint_file_path = self.data_dir / self.FINGERPRINT_FILE
        self._load_fingerprint()

    def _get_machine_fingerprint(self) -> str:
        """
        Generate machine fingerprint based on hardware/OS info

        Components:
        - Hostname
        - Platform (Windows/Linux/macOS)
        - Processor
        - MAC address (if available)

        Returns:
            Fingerprint hash
        """
        fingerprint_data = {
            "hostname": socket.gethostname(),
            "platform": platform.system(),
            "platform_version": platform.release(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
        }

        # Get MAC address
        try:
            mac = uuid.getnode()
            fingerprint_data["mac_address"] = format(mac, "012x")
        except Exception as e:
            logger.warning(f"Failed to get MAC address: {e}")

        # Create fingerprint hash
        fingerprint_str = json.dumps(fingerprint_data, sort_keys=True)
        fingerprint_hash = hashlib.sha256(fingerprint_str.encode()).hexdigest()

        logger.debug(f"Machine fingerprint: {fingerprint_hash[:16]}...")

        return fingerprint_hash

    def _load_fingerprint(self) -> str:
        """
        Load or generate machine fingerprint

        Fingerprint is saved to file to ensure consistency

        Returns:
            Machine fingerprint
        """
        if self.fingerprint_file_path.exists():
            try:
                with open(self.fingerprint_file_path, "r") as f:
                    data = json.load(f)
                    self.machine_fingerprint = data.get("fingerprint")
                    self.fingerprint_created_at = data.get("created_at")
                    logger.info("Machine fingerprint loaded from file")
                    return self.machine_fingerprint
            except Exception as e:
                logger.warning(f"Failed to load fingerprint: {e}")

        # Generate new fingerprint
        self.machine_fingerprint = self._get_machine_fingerprint()
        self.fingerprint_created_at = datetime.now().isoformat()

        # Save to file
        try:
            with open(self.fingerprint_file_path, "w") as f:
                json.dump(
                    {
                        "fingerprint": self.machine_fingerprint,
                        "created_at": self.fingerprint_created_at,
                    },
                    f,
                    indent=2,
                )
            logger.info("Machine fingerprint saved")
        except Exception as e:
            logger.warning(f"Failed to save fingerprint: {e}")

        return self.machine_fingerprint

    def generate_activation_code(
        self,
        license_key: str,
        duration_days: Optional[int] = None,
    ) -> str:
        """
        Generate activation code for this machine

        Args:
            license_key: Master license key
            duration_days: License duration (None = perpetual)

        Returns:
            Activation code
        """
        data = {
            "fingerprint": self.machine_fingerprint,
            "license_key": license_key,
            "created_at": datetime.now().isoformat(),
        }

        if duration_days:
            expiration = datetime.now() + timedelta(days=duration_days)
            data["expires_at"] = expiration.isoformat()

        # Create activation hash
        data_str = json.dumps(data, sort_keys=True)
        activation_code = hashlib.sha256(data_str.encode()).hexdigest()

        logger.info(
            f"Generated activation code: {activation_code[:16]}... "
            f"(duration: {duration_days} days)" if duration_days else "(perpetual)"
        )

        return activation_code

    def validate_activation_code(
        self,
        activation_code: str,
        license_key: str,
    ) -> bool:
        """
        Validate activation code

        Args:
            activation_code: Code to validate
            license_key: License key for validation

        Returns:
            True if valid
        """
        # Generate expected code
        expected_code = self.generate_activation_code(license_key)

        if activation_code != expected_code:
            logger.warning("Invalid activation code")
            return False

        logger.info("Activation code is valid")
        return True

    def activate_application(
        self,
        activation_code: str,
        license_key: str,
        duration_days: Optional[int] = None,
    ) -> bool:
        """
        Activate application with code

        Args:
            activation_code: Activation code
            license_key: License key
            duration_days: License duration

        Returns:
            True if activation successful
        """
        # Validate code
        if not self.validate_activation_code(activation_code, license_key):
            return False

        # Save activation file
        try:
            activation_data = {
                "activated": True,
                "activation_code": activation_code,
                "license_key": license_key,
                "machine_fingerprint": self.machine_fingerprint,
                "activated_at": datetime.now().isoformat(),
            }

            if duration_days:
                expiration = datetime.now() + timedelta(days=duration_days)
                activation_data["expires_at"] = expiration.isoformat()

            with open(self.activation_file_path, "w") as f:
                json.dump(activation_data, f, indent=2)

            logger.info("Application activated successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to save activation: {e}")
            return False

    def load_activation(self) -> Optional[Dict[str, Any]]:
        """
        Load activation status

        Returns:
            Activation data or None if not activated
        """
        if not self.activation_file_path.exists():
            logger.debug("No activation file found")
            return None

        try:
            with open(self.activation_file_path, "r") as f:
                activation_data = json.load(f)

            # Check if fingerprint matches
            if activation_data.get("machine_fingerprint") != self.machine_fingerprint:
                logger.warning("Machine fingerprint mismatch")
                return None

            # Check expiration
            if "expires_at" in activation_data:
                expires_at = datetime.fromisoformat(
                    activation_data["expires_at"]
                )
                if datetime.now() > expires_at:
                    logger.warning("Activation license expired")
                    return None

            logger.info("Activation loaded successfully")
            return activation_data

        except Exception as e:
            logger.error(f"Failed to load activation: {e}")
            return None

    def is_activated(self) -> bool:
        """
        Check if application is activated

        Returns:
            True if activated and valid
        """
        activation = self.load_activation()
        return activation is not None and activation.get("activated") is True

    def get_activation_status(self) -> Dict[str, Any]:
        """
        Get detailed activation status

        Returns:
            Status information
        """
        activation = self.load_activation()

        if not activation:
            return {
                "activated": False,
                "machine_fingerprint": self.machine_fingerprint,
                "message": "Application not activated",
            }

        # Check expiration
        expires_at = None
        days_remaining = None

        if "expires_at" in activation:
            expires_at = activation["expires_at"]
            expiration_date = datetime.fromisoformat(expires_at)
            days_remaining = (expiration_date - datetime.now()).days

        return {
            "activated": True,
            "machine_fingerprint": self.machine_fingerprint,
            "activated_at": activation.get("activated_at"),
            "expires_at": expires_at,
            "days_remaining": days_remaining,
            "license_key": activation.get("license_key", "unknown")[:10] + "***",
        }

    def deactivate_application(self) -> bool:
        """
        Deactivate application (remove activation file)

        Returns:
            True if successful
        """
        try:
            if self.activation_file_path.exists():
                self.activation_file_path.unlink()
                logger.info("Application deactivated")
            return True
        except Exception as e:
            logger.error(f"Failed to deactivate: {e}")
            return False


# Global activation service instance
_activation_service: Optional[ActivationService] = None


def get_activation_service() -> ActivationService:
    """
    Get or create global activation service instance

    Returns:
        ActivationService instance
    """
    global _activation_service

    if _activation_service is None:
        _activation_service = ActivationService()

    return _activation_service

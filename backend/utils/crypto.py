"""Credential and encryption utilities"""

import keyring
from typing import Optional
from app.config import settings
from utils.logger import logger


def save_credential(service: str, username: str, password: str) -> bool:
    """
    Save credential securely using system keyring

    Args:
        service: Service name
        username: Username/provider name
        password: Password/API key

    Returns:
        True if successful
    """
    try:
        keyring.set_password(service, username, password)
        logger.debug(f"Credential saved for {service}:{username}")
        return True
    except Exception as e:
        logger.error(f"Failed to save credential: {e}")
        return False


def get_credential(service: str, username: str) -> Optional[str]:
    """
    Retrieve credential from system keyring

    Args:
        service: Service name
        username: Username/provider name

    Returns:
        Password/API key or None if not found
    """
    try:
        password = keyring.get_password(service, username)
        if password:
            logger.debug(f"Credential retrieved for {service}:{username}")
        return password
    except Exception as e:
        logger.error(f"Failed to get credential: {e}")
        return None


def delete_credential(service: str, username: str) -> bool:
    """
    Delete credential from system keyring

    Args:
        service: Service name
        username: Username/provider name

    Returns:
        True if successful
    """
    try:
        keyring.delete_password(service, username)
        logger.debug(f"Credential deleted for {service}:{username}")
        return True
    except Exception as e:
        # Credential might not exist, which is fine
        logger.debug(f"Failed to delete credential: {e}")
        return False


def save_api_key(provider_name: str, api_key: str) -> bool:
    """
    Save API key for LLM provider

    Args:
        provider_name: Name of the LLM provider
        api_key: API key/secret

    Returns:
        True if successful
    """
    return save_credential(settings.keyring_service_name, provider_name, api_key)


def get_api_key(provider_name: str) -> Optional[str]:
    """
    Get API key for LLM provider

    Args:
        provider_name: Name of the LLM provider

    Returns:
        API key or None
    """
    return get_credential(settings.keyring_service_name, provider_name)


def delete_api_key(provider_name: str) -> bool:
    """
    Delete API key for LLM provider

    Args:
        provider_name: Name of the LLM provider

    Returns:
        True if successful
    """
    return delete_credential(settings.keyring_service_name, provider_name)

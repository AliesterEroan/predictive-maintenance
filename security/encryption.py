"""
Encryption utilities for the Industry 4.0 Predictive Maintenance System.
Provides AES-256 encryption for sensitive data.
"""

import base64
import os
from typing import Optional, Tuple
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from shared.logger import get_logger

logger = get_logger(__name__)


class EncryptionManager:
    """Manages encryption and decryption of sensitive data."""
    
    def __init__(self, master_key: Optional[str] = None):
        """
        Initialize encryption manager.
        
        Args:
            master_key: Optional master key for encryption. If not provided, generates one.
        """
        if master_key:
            self.key = self._derive_key(master_key)
        else:
            self.key = Fernet.generate_key()
        
        self.cipher = Fernet(self.key)
        logger.info("Encryption manager initialized")
    
    def _derive_key(self, password: str, salt: Optional[bytes] = None) -> bytes:
        """
        Derive a cryptographic key from a password using PBKDF2.
        
        Args:
            password: Password string
            salt: Optional salt bytes. If not provided, generates random salt.
            
        Returns:
            32-byte key suitable for Fernet
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    def encrypt(self, data: str) -> str:
        """
        Encrypt a string.
        
        Args:
            data: Plain text string to encrypt
            
        Returns:
            Encrypted string (base64 encoded)
        """
        try:
            encrypted = self.cipher.encrypt(data.encode())
            return base64.urlsafe_b64encode(encrypted).decode()
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt a string.
        
        Args:
            encrypted_data: Encrypted string (base64 encoded)
            
        Returns:
            Decrypted plain text string
        """
        try:
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted = self.cipher.decrypt(encrypted_bytes)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_dict(self, data_dict: dict, keys_to_encrypt: list) -> dict:
        """
        Encrypt specific keys in a dictionary.
        
        Args:
            data_dict: Dictionary with data
            keys_to_encrypt: List of keys to encrypt
            
        Returns:
            Dictionary with specified keys encrypted
        """
        result = data_dict.copy()
        for key in keys_to_encrypt:
            if key in result and result[key]:
                result[key] = self.encrypt(str(result[key]))
        return result
    
    def decrypt_dict(self, data_dict: dict, keys_to_decrypt: list) -> dict:
        """
        Decrypt specific keys in a dictionary.
        
        Args:
            data_dict: Dictionary with encrypted data
            keys_to_decrypt: List of keys to decrypt
            
        Returns:
            Dictionary with specified keys decrypted
        """
        result = data_dict.copy()
        for key in keys_to_decrypt:
            if key in result and result[key]:
                try:
                    result[key] = self.decrypt(result[key])
                except Exception:
                    # If decryption fails, leave as-is
                    pass
        return result
    
    def get_key(self) -> str:
        """
        Get the current encryption key.
        
        Returns:
            Base64 encoded key string
        """
        return self.key.decode()
    
    @staticmethod
    def generate_key() -> str:
        """
        Generate a new random encryption key.
        
        Returns:
            Base64 encoded key string
        """
        return Fernet.generate_key().decode()


class SecureDataStorage:
    """Helper class for storing sensitive data securely."""
    
    def __init__(self, encryption_manager: EncryptionManager):
        """
        Initialize secure data storage.
        
        Args:
            encryption_manager: EncryptionManager instance
        """
        self.encryption = encryption_manager
    
    def store_password(self, password: str) -> str:
        """
        Encrypt and store a password.
        
        Args:
            password: Plain text password
            
        Returns:
            Encrypted password string
        """
        return self.encryption.encrypt(password)
    
    def retrieve_password(self, encrypted_password: str) -> str:
        """
        Retrieve and decrypt a password.
        
        Args:
            encrypted_password: Encrypted password string
            
        Returns:
            Decrypted password string
        """
        return self.encryption.decrypt(encrypted_password)
    
    def store_api_key(self, api_key: str) -> str:
        """
        Encrypt and store an API key.
        
        Args:
            api_key: Plain text API key
            
        Returns:
            Encrypted API key string
        """
        return self.encryption.encrypt(api_key)
    
    def retrieve_api_key(self, encrypted_api_key: str) -> str:
        """
        Retrieve and decrypt an API key.
        
        Args:
            encrypted_api_key: Encrypted API key string
            
        Returns:
            Decrypted API key string
        """
        return self.encryption.decrypt(encrypted_api_key)

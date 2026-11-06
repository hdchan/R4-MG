from pathlib import Path

from cryptography.fernet import Fernet

from AppCore.Config import Configuration, ConfigurationManager


class Encryptor:
    def __init__(self, configuration_manager: ConfigurationManager):
        self._configuration_manager = configuration_manager
        self._load_key()

    @property
    def _configuration(self) -> Configuration:
        return self._configuration_manager.configuration

    def _load_key(self):
        my_file = Path(self._configuration.cryptography_key_file_path)
        if not my_file.is_file():
            key = Fernet.generate_key()
            with open(my_file, "wb") as key_file:
                key_file.write(key)
        
        with open(my_file, "rb") as key_file:
            loaded_key = key_file.read()
            self._cipher = Fernet(loaded_key)

    def encrypt(self, value: str):
        return self._cipher.encrypt(value.encode())

    def decrypt(self, encrypted_bytes):
        decrypted_text = self._cipher.decrypt(encrypted_bytes).decode()
        return decrypted_text
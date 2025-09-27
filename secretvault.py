#!/usr/bin/env python3
"""
🏰✨ SecretVault: Your Legendary API Key Storage System ✨🏰
A secure, character-rich system for storing and retrieving API keys with multiple storage backends.
"""

import os
import json
import sqlite3
import getpass
import base64
from typing import Dict, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

VAULT_ART = r"""
╔════════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   🏰✨ WELCOME TO THE LEGENDARY SECRET VAULT ✨🏰                ║
║                                                                  ║
║      ┌────────────────────────────────────────────────────┐      ║
║      │   ____                                             │      ║
║      │  |    |  _____  _____   ___   ___   ___            │      ║
║      │  | [] | |     ||  _  | |   | |   | |   |           │      ║
║      │  |____| |_____| \___/  |___| |___| |___|           │      ║
║      │       🗝️  Guarding Your Digital Treasures! 🗝️      │      ║
║      └────────────────────────────────────────────────────┘      ║
║                                                                  ║
║   🧙‍♂️ Only the worthy may unlock its mysteries...               ║
╚════════════════════════════════════════════════════════════════════╝
"""

def print_vault_art():
    print(VAULT_ART)

class EncryptionManager:
    """Handles encryption and decryption of sensitive data."""
    def __init__(self, master_password: str):
        self.master_password = master_password.encode()
        self.salt = b'secrets_manager_salt_2024'  # In production, use random salt
        self.key = self._derive_key()
        self.cipher = Fernet(self.key)
    def _derive_key(self) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=self.salt,
            iterations=100000,
        )
        return base64.urlsafe_b64encode(kdf.derive(self.master_password))
    def encrypt(self, data: str) -> str:
        encrypted_data = self.cipher.encrypt(data.encode())
        return base64.urlsafe_b64encode(encrypted_data).decode()
    def decrypt(self, encrypted_data: str) -> str:
        try:
            decoded_data = base64.urlsafe_b64decode(encrypted_data.encode())
            decrypted_data = self.cipher.decrypt(decoded_data)
            return decrypted_data.decode()
        except Exception as e:
            raise ValueError(f"Decryption failed: {str(e)}")

class InMemoryStorage:
    """In-memory storage implementation."""
    def __init__(self, encryption_manager: EncryptionManager):
        self.storage: Dict[str, str] = {}
        self.encryption_manager = encryption_manager
    def store(self, service_name: str, api_key: str) -> bool:
        try:
            encrypted_key = self.encryption_manager.encrypt(api_key)
            self.storage[service_name.lower()] = encrypted_key
            return True
        except Exception as e:
            print(f"🛑 Error storing key: {e}")
            return False
    def retrieve(self, service_name: str) -> Optional[str]:
        try:
            encrypted_key = self.storage.get(service_name.lower())
            if encrypted_key:
                return self.encryption_manager.decrypt(encrypted_key)
            return None
        except Exception as e:
            print(f"🛑 Error retrieving key: {e}")
            return None
    def list_services(self) -> list:
        return sorted(list(self.storage.keys()))
    def delete(self, service_name: str) -> bool:
        if service_name.lower() in self.storage:
            del self.storage[service_name.lower()]
            return True
        return False

class FileStorage:
    """File-based storage implementation."""
    def __init__(self, encryption_manager: EncryptionManager, filename: str = "secrets.json"):
        self.filename = filename
        self.encryption_manager = encryption_manager
        self._ensure_file_exists()
    def _ensure_file_exists(self):
        if not os.path.exists(self.filename):
            with open(self.filename, 'w') as f:
                json.dump({}, f)
    def _load_data(self) -> Dict[str, str]:
        try:
            with open(self.filename, 'r') as f:
                return json.load(f)
        except Exception:
            return {}
    def _save_data(self, data: Dict[str, str]):
        with open(self.filename, 'w') as f:
            json.dump(data, f, indent=2)
    def store(self, service_name: str, api_key: str) -> bool:
        try:
            data = self._load_data()
            encrypted_key = self.encryption_manager.encrypt(api_key)
            data[service_name.lower()] = encrypted_key
            self._save_data(data)
            return True
        except Exception as e:
            print(f"🛑 Error storing key: {e}")
            return False
    def retrieve(self, service_name: str) -> Optional[str]:
        try:
            data = self._load_data()
            encrypted_key = data.get(service_name.lower())
            if encrypted_key:
                return self.encryption_manager.decrypt(encrypted_key)
            return None
        except Exception as e:
            print(f"🛑 Error retrieving key: {e}")
            return None
    def list_services(self) -> list:
        data = self._load_data()
        return sorted(list(data.keys()))
    def delete(self, service_name: str) -> bool:
        data = self._load_data()
        if service_name.lower() in data:
            del data[service_name.lower()]
            self._save_data(data)
            return True
        return False

class DatabaseStorage:
    """SQLite database storage implementation."""
    def __init__(self, encryption_manager: EncryptionManager, db_file: str = "secrets.db"):
        self.db_file = db_file
        self.encryption_manager = encryption_manager
        self._init_database()
    def _init_database(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_keys (
                service_name TEXT PRIMARY KEY,
                encrypted_key TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        conn.close()
    def store(self, service_name: str, api_key: str) -> bool:
        try:
            encrypted_key = self.encryption_manager.encrypt(api_key)
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO api_keys (service_name, encrypted_key, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
            ''', (service_name.lower(), encrypted_key))
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"🛑 Error storing key: {e}")
            return False
    def retrieve(self, service_name: str) -> Optional[str]:
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute('SELECT encrypted_key FROM api_keys WHERE service_name = ?', 
                         (service_name.lower(),))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return self.encryption_manager.decrypt(result[0])
            return None
        except Exception as e:
            print(f"🛑 Error retrieving key: {e}")
            return None
    def list_services(self) -> list:
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute('SELECT service_name FROM api_keys ORDER BY service_name')
            results = cursor.fetchall()
            conn.close()
            return [row[0] for row in results]
        except Exception:
            return []
    def delete(self, service_name: str) -> bool:
        try:
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()
            cursor.execute('DELETE FROM api_keys WHERE service_name = ?', 
                         (service_name.lower(),))
            deleted = cursor.rowcount > 0
            conn.commit()
            conn.close()
            return deleted
        except Exception:
            return False

class SecretsManager:
    """Main secrets manager application."""
    def __init__(self):
        self.storage = None
        self.encryption_manager = None
    def authenticate(self) -> bool:
        print("\n🌟 Vault Authentication - Prove your worth, Guardian! 🌟")
        print("-" * 55)
        max_attempts = 3
        for attempt in range(max_attempts):
            master_password = getpass.getpass("🔐 Enter your master password: ")
            if len(master_password) < 8:
                print(f"🛡️ Password must be at least 8 characters. ({max_attempts - attempt - 1} attempts left)")
                continue
            try:
                self.encryption_manager = EncryptionManager(master_password)
                print("🟢 Authentication successful! The vault doors creak open... 🏰")
                return True
            except Exception as e:
                print(f"🛑 Authentication failed: {e}")
        print("🛑 Too many failed attempts. The vault remains sealed! 🔒")
        return False
    def choose_storage_backend(self):
        print("\n📦 Choose Your Storage Artifact:")
        print("  1️⃣  In-Memory Potion (temporary magic)")
        print("  2️⃣  File Scroll (JSON parchment)")
        print("  3️⃣  Database Crystal (SQLite relic)")
        while True:
            try:
                choice = input("\n🪄 Enter your choice (1-3): ").strip()
                if choice == '1':
                    self.storage = InMemoryStorage(self.encryption_manager)
                    print("✨ Using In-Memory Potion! ⚗️")
                    break
                elif choice == '2':
                    self.storage = FileStorage(self.encryption_manager)
                    print("📜 Using File Scroll! 📰")
                    break
                elif choice == '3':
                    self.storage = DatabaseStorage(self.encryption_manager)
                    print("🔮 Using Database Crystal! 🧊")
                    break
                else:
                    print("🛑 Invalid choice. Please enter 1, 2, or 3.")
            except KeyboardInterrupt:
                print("\n👋 Farewell, Guardian!")
                return False
        return True
    def store_api_key(self):
        print("\n🗝️  Store New API Key - Add a treasure to the vault!")
        print("---------------------------------------------------")
        try:
            service_name = input("🐉 Service Name: ").strip()
            if not service_name:
                print("🛑 Service name cannot be empty.")
                return
            api_key = getpass.getpass("🧙‍♂️ API Key (hidden): ").strip()
            if not api_key:
                print("🛑 API key cannot be empty.")
                return
            if self.storage.store(service_name, api_key):
                print(f"🎉 The '{service_name}' key is now guarded by dragons! 🐲")
            else:
                print("🛑 Failed to store API key.")
        except KeyboardInterrupt:
            print("\n🛑 Operation cancelled.")
        except Exception as e:
            print(f"🛑 Error: {e}")
    def retrieve_api_key(self):
        print("\n🔍 Retrieve API Key - Seek your secrets!")
        print("----------------------------------------")
        try:
            service_name = input("🦄 Service Name: ").strip()
            if not service_name:
                print("🛑 Service name cannot be empty.")
                return
            api_key = self.storage.retrieve(service_name)
            if api_key:
                print(f"🗝️ Secret for '{service_name}': {api_key} 🗝️")
            else:
                print(f"🙈 No API key found for '{service_name}'.")
        except KeyboardInterrupt:
            print("\n🛑 Operation cancelled.")
        except Exception as e:
            print(f"🛑 Error: {e}")
    def list_services(self):
        print("\n🗂️  Vault Inventory - Your stored treasures:")
        print("----------------------------------------------")
        try:
            services = self.storage.list_services()
            if services:
                for i, service in enumerate(services, 1):
                    print(f"  {i}. {service} 🌟")
            else:
                print("🙈 The vault is empty! Add some secrets to get started.")
        except Exception as e:
            print(f"🛑 Error: {e}")
    def delete_api_key(self):
        print("\n🗑️  Delete API Key - Banish a service from the vault!")
        print("-----------------------------------------------------")
        try:
            service_name = input("⚔️ Service Name to delete: ").strip()
            if not service_name:
                print("🛑 Service name cannot be empty.")
                return
            confirm = input(f"❓ Are you sure you want to delete '{service_name}'? (y/N): ")
            if confirm.lower() != 'y':
                print("🛡️ Deletion cancelled. The key remains protected.")
                return
            if self.storage.delete(service_name):
                print(f"🔥 '{service_name}' has been purged from the vault. Farewell! 👋")
            else:
                print(f"🙈 No API key found for '{service_name}'.")
        except KeyboardInterrupt:
            print("\n🛑 Operation cancelled.")
        except Exception as e:
            print(f"🛑 Error: {e}")
    def run(self):
        print_vault_art()
        print("\n🧙‍♂️ Welcome, Guardian! The vault awaits your command.")
        # Authentication
        if not self.authenticate():
            return
        # Choose storage backend
        if not self.choose_storage_backend():
            return
        # Main menu loop
        while True:
            print("\n" + "=" * 60)
            print("🏰 SECRET VAULT MAIN MENU - Choose your quest! 🏰")
            print("=" * 60)
            print("  1️⃣  Store a new API Key 🗝️")
            print("  2️⃣  Retrieve an API Key 🔍")
            print("  3️⃣  List all Services 🗂️")
            print("  4️⃣  Delete a Service 🗑️")
            print("  5️⃣  Exit the Vault 🚪")
            try:
                choice = input("\n🪄 Pick your quest (1-5): ").strip()
                if choice == '1':
                    self.store_api_key()
                elif choice == '2':
                    self.retrieve_api_key()
                elif choice == '3':
                    self.list_services()
                elif choice == '4':
                    self.delete_api_key()
                elif choice == '5':
                    print("\n🔒 The vault closes. May your secrets stay safe! 🏰✨")
                    break
                else:
                    print("🛑 Invalid choice. Please enter 1-5.")
            except KeyboardInterrupt:
                print("\n👋 Farewell, Guardian!")
                break
            except Exception as e:
                print(f"🛑 Unexpected error: {e}")

def main():
    try:
        secrets_manager = SecretsManager()
        secrets_manager.run()
    except Exception as e:
        print(f"🛑 Fatal error: {e}")

if __name__ == "__main__":
    main()
    
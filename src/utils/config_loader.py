"""
Configuration loader with environment variable support
"""
import os
import yaml
from pathlib import Path
from dotenv import load_dotenv
from string import Template

# Load environment variables
load_dotenv()

class ConfigLoader:
    """Load and manage configuration with environment variable substitution"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
    
    def _load_config(self) -> dict:
        """Load YAML config and substitute environment variables"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            config_text = f.read()
        
        # Substitute environment variables
        template = Template(config_text)
        config_text = template.safe_substitute(os.environ)
        
        # Parse YAML
        config = yaml.safe_load(config_text)
        return config
    
    def get(self, key_path: str, default=None):
        """
        Get config value using dot notation
        Example: config.get('api_keys.anthropic_api_key')
        """
        keys = key_path.split('.')
        value = self.config
        
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def reload(self):
        """Reload configuration from file"""
        self.config = self._load_config()

# Global config instance
config = ConfigLoader() 
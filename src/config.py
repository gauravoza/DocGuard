import yaml
import os
from pathlib import Path

class Config:
    def __init__(self, config_path="config.yaml"):
        self.config_path = config_path
        self.load_config()
    
    def load_config(self):
        """Load configuration from YAML file"""
        default_config = {
            'embedding': {
                'model_name': 'all-MiniLM-L6-v2',
                'chunk_size': 500,
                'chunk_overlap': 50
            },
            'llm': {
                'model_path': './models/llama-2-7b-chat.q4_0.gguf',
                'max_tokens': 2048,
                'temperature': 0.1,
                'context_window': 4096
            },
            'vector_store': {
                'type': 'chroma',
                'persist_directory': './data/chroma_db',
                'collection_name': 'documents'
            },
            'retrieval': {
                'top_k': 5,
                'score_threshold': 0.7
            },
            'documents': {
                'input_directory': './documents',
                'supported_formats': ['.pdf', '.txt', '.docx', '.md']
            }
        }
        
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r') as f:
                user_config = yaml.safe_load(f)
                self._merge_configs(default_config, user_config)
        
        self.config = default_config
    
    def _merge_configs(self, default, user):
        """Recursively merge user config with default config"""
        for key, value in user.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_configs(default[key], value)
            else:
                default[key] = value
    
    def get(self, key_path, default=None):
        """Get config value using dot notation (e.g., 'embedding.model_name')"""
        keys = key_path.split('.')
        value = self.config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value

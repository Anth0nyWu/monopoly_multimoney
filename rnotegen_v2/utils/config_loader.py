"""
Configuration loader utility for V2.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


class ConfigLoader:
    """Handles loading configuration from various sources."""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.authors_dir = self.config_dir / "authors"
        self.platforms_dir = self.config_dir / "platforms"
        
        # Load environment variables
        env_file = self.config_dir / ".env"
        if env_file.exists():
            load_dotenv(env_file)
        
        # Load configurations
        self.writer_config = self._load_yaml_config("writer_config.yaml")
        self.reviewer_config = self._load_yaml_config("reviewer_config.yaml")
        self.env_config = dict(os.environ)

    @staticmethod
    def _deep_merge(base: dict, override: dict) -> dict:
        """Recursively merge override into base, returning a new dict."""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = ConfigLoader._deep_merge(result[key], value)
            else:
                result[key] = value
        return result

    def list_authors(self):
        """Return available author names (YAML filenames without extension)."""
        if not self.authors_dir.exists():
            return []
        return sorted(p.stem for p in self.authors_dir.glob("*.yaml"))

    def list_platforms(self):
        """Return available platform names (YAML filenames without extension)."""
        if not self.platforms_dir.exists():
            return []
        return sorted(p.stem for p in self.platforms_dir.glob("*.yaml"))
    
    def _load_yaml_config(self, filename: str) -> Dict[str, Any]:
        """Load YAML configuration file."""
        config_file = self.config_dir / filename
        
        if not config_file.exists():
            raise FileNotFoundError(f"Config file not found: {config_file}")
        
        with open(config_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def get_openai_config(self) -> Dict[str, str]:
        """Get OpenAI configuration."""
        return {
            "api_key": self.env_config.get("OPENAI_API_KEY"),
            "base_url": self.env_config.get("OPENAI_BASE_URL"),
            "model": self.env_config.get("OPENAI_MODEL", "GPT-4o"),
            "temperature": float(self.env_config.get("OPENAI_TEMPERATURE", 0.7))
        }
    
    def get_mcp_config(self) -> Dict[str, str]:
        """Get MCP server configuration."""
        return {
            "server_url": self.env_config.get("MCP_SERVER_URL", "http://localhost:5000"),
            "timeout": int(self.env_config.get("MCP_TIMEOUT", 30))
        }
    
    def get_rednote_config(self) -> Dict[str, str]:
        """Get RedNote platform configuration."""
        return {
            "access_token": self.env_config.get("REDNOTE_ACCESS_TOKEN"),
            "app_id": self.env_config.get("REDNOTE_APP_ID"),
            "app_secret": self.env_config.get("REDNOTE_APP_SECRET"),
            "api_base": self.env_config.get("REDNOTE_API_BASE", "https://api.xiaohongshu.com")
        }
    
    def get_content_config(self) -> Dict[str, Any]:
        """Get content generation configuration."""
        return {
            "quality_threshold": float(self.env_config.get("CONTENT_QUALITY_THRESHOLD", 7.0)),
            "max_retry_attempts": int(self.env_config.get("MAX_RETRY_ATTEMPTS", 2)),
            "enable_fact_checking": self.env_config.get("ENABLE_FACT_CHECKING", "true").lower() == "true",
            "enable_internet_research": self.env_config.get("ENABLE_INTERNET_RESEARCH", "true").lower() == "true",
            "max_research_queries": int(self.env_config.get("MAX_RESEARCH_QUERIES", 5))
        }

    # --- Aliases used by main.py ---
    def load_writer_config(self, author: str = None) -> Dict[str, Any]:
        """Load writer config, optionally merging an author persona override."""
        base = self.writer_config
        if not author or author == "default":
            return base

        author_file = self.authors_dir / f"{author}.yaml"
        if not author_file.exists():
            available = self.list_authors()
            raise FileNotFoundError(
                f"Author '{author}' not found. Available: {available}"
            )

        with open(author_file, 'r', encoding='utf-8') as f:
            author_overrides = yaml.safe_load(f)

        # Merge author overrides into the writer section
        merged_writer = self._deep_merge(base["writer"], author_overrides)
        return {**base, "writer": merged_writer}

    def load_platform_config(self, platform: str = "xiaohongshu") -> Dict[str, Any]:
        """Load platform config from config/platforms/{platform}.yaml."""
        platform_file = self.platforms_dir / f"{platform}.yaml"
        if not platform_file.exists():
            available = self.list_platforms()
            raise FileNotFoundError(
                f"Platform '{platform}' not found. Available: {available}"
            )
        with open(platform_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def load_reviewer_config(self) -> Dict[str, Any]:
        return self.reviewer_config

    def load_openai_config(self) -> Dict[str, Any]:
        return self.get_openai_config()

    def load_publisher_config(self) -> Dict[str, Any]:
        publisher_yaml = self.writer_config.get("publisher", {})
        rednote_env = self.get_rednote_config()
        # Merge: YAML publisher section + env-based rednote config
        return {
            **rednote_env,
            "rednote": {
                **rednote_env,
                "xhs_mcp_url": publisher_yaml.get("xhs_mcp_url", "http://localhost:8000"),
                "default_images": publisher_yaml.get("default_images", []),
            }
        }
from typing import Dict, Any, List
import yaml
import os


class ConfigManager:
    _instance = None

    def __init__(self):
        self.config: Dict[str, Any] = {}
        self.load_config()

    @classmethod
    def instance(cls) -> "ConfigManager":
        if cls._instance is None:
            cls._instance = ConfigManager()
        return cls._instance

    def load_config(self, config_path: str = None):
        default_path = os.path.join(os.path.dirname(__file__), "config.yaml")
        
        if config_path and os.path.exists(config_path):
            path = config_path
        elif os.path.exists(default_path):
            path = default_path
        else:
            self.config = self._get_default_config()
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                self.config = yaml.safe_load(f)
        except Exception:
            self.config = self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        return {
            "system": {
                "name": "Multi-Agent Collaboration System",
                "version": "1.0.0",
                "log_level": "INFO"
            },
            "agents": {
                "operations": {
                    "enabled": True,
                    "name": "Operations Agent",
                    "max_concurrent_tasks": 10
                },
                "customer_service": {
                    "enabled": True,
                    "name": "Customer Service Agent",
                    "max_concurrent_tasks": 5
                },
                "analytics": {
                    "enabled": True,
                    "name": "Analytics Agent",
                    "max_concurrent_tasks": 3
                },
                "scheduler": {
                    "enabled": True,
                    "name": "Scheduler Agent",
                    "max_concurrent_tasks": 20
                },
                "marketing": {
                    "enabled": True,
                    "name": "Marketing Agent",
                    "max_concurrent_tasks": 5
                }
            },
            "communication": {
                "message_timeout": 30,
                "max_retries": 3,
                "retry_delay": 1
            },
            "workflow": {
                "max_instances": 100,
                "execution_timeout": 300,
                "cleanup_interval": 60
            },
            "logging": {
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file_path": "logs/system.log"
            }
        }

    def get(self, key: str, default: Any = None) -> Any:
        keys = key.split(".")
        value = self.config
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default

    def set(self, key: str, value: Any):
        keys = key.split(".")
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def save_config(self, path: str = None):
        if not path:
            path = os.path.join(os.path.dirname(__file__), "config.yaml")
        
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)

    def get_agent_config(self, agent_type: str) -> Dict[str, Any]:
        return self.config.get("agents", {}).get(agent_type, {})

    def get_enabled_agents(self) -> List[str]:
        agents = []
        for agent_type, config in self.config.get("agents", {}).items():
            if config.get("enabled", False):
                agents.append(agent_type)
        return agents
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import computed_field
from functools import lru_cache


class Settings(BaseSettings):
    bot_token: str
    admin_id: int

    # Thresholds
    cpu_threshold: int = 90
    memory_threshold: int = 90
    disk_threshold: int = 90

    # Intervals
    check_interval: int = 30
    alert_cooldown: int = 300

    # Services and hosts (comma-separated strings)
    watched_services_str: str = "nginx,postgresql"
    ping_hosts_str: str = "8.8.8.8,1.1.1.1"

    # Database
    db_path: str = "./alerts.db"

    @computed_field
    @property
    def watched_services(self) -> list[str]:
        return [s.strip() for s in self.watched_services_str.split(",") if s.strip()]

    @computed_field
    @property
    def ping_hosts(self) -> list[str]:
        return [h.strip() for h in self.ping_hosts_str.split(",") if h.strip()]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()

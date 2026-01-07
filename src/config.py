"""
Configuration management for the Asana seed data generator.

Loads settings from environment variables and .env file.
"""

import os
from pathlib import Path
from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # LLM Provider Configuration
    llm_provider: Literal["openai", "anthropic"] = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-3-haiku-20240307"
    llm_temperature: float = 0.7
    llm_max_tokens: int = 1000
    llm_rate_limit_rpm: int = 60
    
    # Scale Configuration
    employee_count: int = 7500
    history_months: int = 6
    company_name: str = "TechScale Solutions"
    company_domain: str = "techscale.io"
    
    # Team Configuration
    team_size_median: int = 75
    team_size_min: int = 5
    team_size_max: int = 150
    
    # Project Configuration
    projects_per_team_min: int = 2
    projects_per_team_max: int = 8
    
    # Task Configuration
    tasks_per_project_min: int = 15
    tasks_per_project_max: int = 150
    
    # Subtask Configuration
    subtask_percentage: float = 0.30
    subtasks_per_task_min: int = 2
    subtasks_per_task_max: int = 8
    
    # Comment Configuration
    comments_per_task_mean: float = 2.5
    comments_per_task_max: int = 25
    
    # Distribution Parameters
    completion_rate_sprint: float = 0.78
    completion_rate_bug: float = 0.65
    completion_rate_ongoing: float = 0.45
    
    due_date_within_week: float = 0.25
    due_date_within_month: float = 0.40
    due_date_within_quarter: float = 0.20
    due_date_none: float = 0.15
    
    unassigned_task_rate: float = 0.15
    weekend_due_date_rate: float = 0.15
    
    # Output Configuration
    database_path: str = "output/asana_simulation.sqlite"
    log_level: str = "INFO"
    random_seed: int = 42
    
    # Scraper Configuration
    enable_scraping: bool = True
    scraper_cache_dir: str = "data/cache"
    scraper_request_delay: float = 1.0
    
    # Performance
    db_batch_size: int = 1000
    llm_parallel_requests: int = 5
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"
    
    @property
    def project_root(self) -> Path:
        """Get the project root directory."""
        return Path(__file__).parent.parent
    
    @property
    def database_full_path(self) -> Path:
        """Get the full path to the database file."""
        return self.project_root / self.database_path
    
    @property
    def cache_dir(self) -> Path:
        """Get the full path to the cache directory."""
        return self.project_root / self.scraper_cache_dir
    
    def get_llm_api_key(self) -> str:
        """Get the API key for the configured LLM provider."""
        if self.llm_provider == "openai":
            return self.openai_api_key
        return self.anthropic_api_key
    
    def get_llm_model(self) -> str:
        """Get the model name for the configured LLM provider."""
        if self.llm_provider == "openai":
            return self.openai_model
        return self.anthropic_model


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """Get the global settings instance."""
    return settings


def reload_settings() -> Settings:
    """Reload settings from environment."""
    global settings
    settings = Settings()
    return settings

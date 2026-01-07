"""
Settings and configuration management.
"""

import os
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class Settings:
    """Configuration settings for the seed data generator."""
    
    # Scale settings
    employee_count: int = 7500
    team_count: int = 100
    history_months: int = 6  # Months of historical data to generate
    projects_per_team_min: int = 3
    projects_per_team_max: int = 12
    tasks_per_project_min: int = 15
    tasks_per_project_max: int = 150
    
    # Subtask settings
    subtask_percentage: float = 0.30  # 30% of tasks have subtasks
    subtasks_per_task_min: int = 2
    subtasks_per_task_max: int = 8
    
    # Comment settings
    comments_per_task_mean: float = 2.5
    
    # Distribution settings
    unassigned_task_rate: float = 0.15  # 15% of tasks are unassigned
    completion_rate_sprint: float = 0.78
    completion_rate_bug: float = 0.65
    completion_rate_ongoing: float = 0.45
    attachment_rate: float = 0.10  # 10% of tasks have attachments
    tag_rate: float = 0.30  # 30% of tasks have tags
    
    # LLM settings
    llm_provider: str = "mock"  # "openai", "anthropic", or "mock"
    llm_model: str = "gpt-4o-mini"
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    llm_enabled: bool = False  # Use fallback templates by default
    
    # Output settings
    output_dir: str = "output"
    database_name: str = "asana_simulation.sqlite"
    db_batch_size: int = 1000  # Batch size for database inserts
    
    # Cache settings
    cache_dir: str = ".cache"
    
    # Workspace settings
    workspace_name: str = "Acme Corporation"
    company_domain: str = "acme-corp.com"
    
    @property
    def database_path(self) -> str:
        return str(Path(self.output_dir) / self.database_name)
    
    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from environment variables."""
        return cls(
            # Scale
            employee_count=int(os.getenv("EMPLOYEE_COUNT", "7500")),
            team_count=int(os.getenv("TEAM_COUNT", "100")),
            history_months=int(os.getenv("HISTORY_MONTHS", "6")),
            projects_per_team_min=int(os.getenv("PROJECTS_PER_TEAM_MIN", "3")),
            projects_per_team_max=int(os.getenv("PROJECTS_PER_TEAM_MAX", "12")),
            tasks_per_project_min=int(os.getenv("TASKS_PER_PROJECT_MIN", "15")),
            tasks_per_project_max=int(os.getenv("TASKS_PER_PROJECT_MAX", "150")),
            
            # Subtasks
            subtask_percentage=float(os.getenv("SUBTASK_PERCENTAGE", "0.30")),
            subtasks_per_task_min=int(os.getenv("SUBTASKS_PER_TASK_MIN", "2")),
            subtasks_per_task_max=int(os.getenv("SUBTASKS_PER_TASK_MAX", "8")),
            
            # Comments
            comments_per_task_mean=float(os.getenv("COMMENTS_PER_TASK_MEAN", "2.5")),
            
            # LLM
            llm_provider=os.getenv("LLM_PROVIDER", "mock"),
            llm_model=os.getenv("LLM_MODEL", "gpt-4o-mini"),
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            llm_enabled=os.getenv("LLM_ENABLED", "false").lower() == "true",
            
            # Output
            output_dir=os.getenv("OUTPUT_DIR", "output"),
            database_name=os.getenv("DATABASE_NAME", "asana_simulation.sqlite"),
            
            # Cache
            cache_dir=os.getenv("CACHE_DIR", ".cache"),
            
            # Workspace
            workspace_name=os.getenv("WORKSPACE_NAME", "Acme Corporation"),
            company_domain=os.getenv("COMPANY_DOMAIN", "acme-corp.com"),
        )
    
    def validate(self) -> list:
        """Validate settings and return any warnings."""
        warnings = []
        
        if self.employee_count < 100:
            warnings.append("Employee count is very low for realistic data")
        elif self.employee_count > 20000:
            warnings.append("Employee count is very high - generation may be slow")
        
        if self.llm_enabled:
            if self.llm_provider == "openai" and not self.openai_api_key:
                warnings.append("LLM enabled with OpenAI but OPENAI_API_KEY not set")
            elif self.llm_provider == "anthropic" and not self.anthropic_api_key:
                warnings.append("LLM enabled with Anthropic but ANTHROPIC_API_KEY not set")
        
        return warnings

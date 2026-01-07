"""
Utilities package.
"""

from .gid import generate_gid, generate_gid_batch
from .dates import (
    generate_timestamp,
    generate_date,
    generate_datetime_between,
    generate_date_between,
    generate_due_date,
    generate_completion_date,
    ensure_temporal_consistency,
    is_weekend,
    adjust_to_weekday,
)
from .distributions import (
    weighted_choice,
    power_law_sample,
    log_normal_sample,
    truncated_normal,
    generate_team_sizes,
    generate_task_count,
    should_be_completed,
    should_have_due_date,
    generate_comment_count,
    generate_follower_count,
    select_assignee_weighted,
)
from .llm import LLMClient, get_llm_client

__all__ = [
    # GID
    "generate_gid",
    "generate_gid_batch",
    # Dates
    "generate_timestamp",
    "generate_date",
    "generate_datetime_between",
    "generate_date_between",
    "generate_due_date",
    "generate_completion_date",
    "ensure_temporal_consistency",
    "is_weekend",
    "adjust_to_weekday",
    # Distributions
    "weighted_choice",
    "power_law_sample",
    "log_normal_sample",
    "truncated_normal",
    "generate_team_sizes",
    "generate_task_count",
    "should_be_completed",
    "should_have_due_date",
    "generate_comment_count",
    "generate_follower_count",
    "select_assignee_weighted",
    # LLM
    "LLMClient",
    "get_llm_client",
]

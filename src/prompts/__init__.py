"""
LLM prompts for generating realistic content.
"""

from .task_names import (
    TASK_NAME_SYSTEM_PROMPT,
    TASK_NAME_USER_PROMPT_TEMPLATE,
    generate_task_name_prompt,
)
from .task_descriptions import (
    TASK_DESCRIPTION_SYSTEM_PROMPT,
    TASK_DESCRIPTION_USER_PROMPT_TEMPLATE,
    generate_task_description_prompt,
)
from .comments import (
    COMMENT_SYSTEM_PROMPT,
    COMMENT_USER_PROMPT_TEMPLATE,
    generate_comment_prompt,
)

__all__ = [
    # Task names
    "TASK_NAME_SYSTEM_PROMPT",
    "TASK_NAME_USER_PROMPT_TEMPLATE",
    "generate_task_name_prompt",
    # Task descriptions
    "TASK_DESCRIPTION_SYSTEM_PROMPT",
    "TASK_DESCRIPTION_USER_PROMPT_TEMPLATE",
    "generate_task_description_prompt",
    # Comments
    "COMMENT_SYSTEM_PROMPT",
    "COMMENT_USER_PROMPT_TEMPLATE",
    "generate_comment_prompt",
]

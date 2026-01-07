"""
Data models for Asana entities.

These Pydantic models define the structure of all Asana entities
and provide validation for generated data.
"""

from datetime import datetime, date
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
from enum import Enum


# =============================================================================
# ENUMS
# =============================================================================

class TeamVisibility(str, Enum):
    SECRET = "secret"
    REQUEST_TO_JOIN = "request_to_join"
    PUBLIC = "public"


class ProjectView(str, Enum):
    LIST = "list"
    BOARD = "board"
    CALENDAR = "calendar"
    TIMELINE = "timeline"


class ProjectPrivacy(str, Enum):
    PUBLIC_TO_WORKSPACE = "public_to_workspace"
    PRIVATE_TO_TEAM = "private_to_team"
    PRIVATE = "private"


class TaskResourceSubtype(str, Enum):
    DEFAULT_TASK = "default_task"
    MILESTONE = "milestone"
    APPROVAL = "approval"


class StoryResourceSubtype(str, Enum):
    COMMENT_ADDED = "comment_added"
    ASSIGNED = "assigned"
    UNASSIGNED = "unassigned"
    DUE_DATE_CHANGED = "due_date_changed"
    SECTION_CHANGED = "section_changed"
    ADDED_TO_PROJECT = "added_to_project"
    REMOVED_FROM_PROJECT = "removed_from_project"
    MARKED_COMPLETE = "marked_complete"
    MARKED_INCOMPLETE = "marked_incomplete"
    LIKED = "liked"
    ATTACHMENT_ADDED = "attachment_added"
    ENUM_CUSTOM_FIELD_CHANGED = "enum_custom_field_changed"
    TEXT_CUSTOM_FIELD_CHANGED = "text_custom_field_changed"
    NUMBER_CUSTOM_FIELD_CHANGED = "number_custom_field_changed"


class CustomFieldType(str, Enum):
    TEXT = "text"
    NUMBER = "number"
    ENUM = "enum"
    MULTI_ENUM = "multi_enum"
    DATE = "date"
    PEOPLE = "people"


class AttachmentSubtype(str, Enum):
    ASANA = "asana"
    DROPBOX = "dropbox"
    GDRIVE = "gdrive"
    ONEDRIVE = "onedrive"
    BOX = "box"
    VIMEO = "vimeo"
    EXTERNAL = "external"


class AccessLevel(str, Enum):
    EDITOR = "editor"
    COMMENTER = "commenter"
    VIEWER = "viewer"


class GoalStatus(str, Enum):
    ON_TRACK = "on_track"
    AT_RISK = "at_risk"
    OFF_TRACK = "off_track"
    ACHIEVED = "achieved"
    DROPPED = "dropped"


# =============================================================================
# ASANA COLORS
# =============================================================================

ASANA_COLORS = [
    "dark-pink", "dark-green", "dark-blue", "dark-red", "dark-teal",
    "dark-brown", "dark-orange", "dark-purple", "dark-warm-gray",
    "light-pink", "light-green", "light-blue", "light-red", "light-teal",
    "light-brown", "light-orange", "light-purple", "light-warm-gray",
    None  # No color
]


# =============================================================================
# BASE MODEL
# =============================================================================

class AsanaEntity(BaseModel):
    """Base model for all Asana entities."""
    gid: str = Field(..., min_length=10, max_length=20, description="Asana GID (numeric string)")
    
    @field_validator('gid')
    @classmethod
    def validate_gid(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError('GID must be a numeric string')
        return v
    
    class Config:
        use_enum_values = True


# =============================================================================
# CORE ENTITIES
# =============================================================================

class Workspace(AsanaEntity):
    """Top-level organization/workspace."""
    name: str
    is_organization: bool = True
    email_domains: Optional[str] = None  # JSON array string
    created_at: str  # ISO 8601


class Team(AsanaEntity):
    """Team within a workspace."""
    name: str
    description: Optional[str] = None
    html_description: Optional[str] = None
    workspace_gid: str
    visibility: TeamVisibility = TeamVisibility.SECRET
    created_at: str


class User(AsanaEntity):
    """User account."""
    name: str
    email: str
    photo_url: Optional[str] = None
    workspace_gid: str
    job_title: Optional[str] = None
    department: Optional[str] = None
    is_active: bool = True
    created_at: str


class TeamMembership(AsanaEntity):
    """User membership in a team."""
    user_gid: str
    team_gid: str
    is_admin: bool = False
    is_guest: bool = False
    created_at: str


class Project(AsanaEntity):
    """Project container for tasks."""
    name: str
    notes: Optional[str] = None
    html_notes: Optional[str] = None
    archived: bool = False
    color: Optional[str] = None
    icon: Optional[str] = None
    default_view: ProjectView = ProjectView.LIST
    due_on: Optional[str] = None  # Date only: YYYY-MM-DD
    start_on: Optional[str] = None
    workspace_gid: str
    team_gid: Optional[str] = None
    owner_gid: Optional[str] = None
    created_by_gid: Optional[str] = None
    privacy_setting: ProjectPrivacy = ProjectPrivacy.PUBLIC_TO_WORKSPACE
    created_at: str
    modified_at: str


class ProjectMembership(AsanaEntity):
    """User membership in a project."""
    user_gid: str
    project_gid: str
    is_owner: bool = False
    access_level: AccessLevel = AccessLevel.EDITOR
    created_at: str


class Section(AsanaEntity):
    """Section within a project."""
    name: str
    project_gid: str
    position: int = 0
    created_at: str


# =============================================================================
# TASKS
# =============================================================================

class Task(AsanaEntity):
    """Task - the fundamental unit of work."""
    name: str
    notes: Optional[str] = None
    html_notes: Optional[str] = None
    resource_subtype: TaskResourceSubtype = TaskResourceSubtype.DEFAULT_TASK
    completed: bool = False
    completed_at: Optional[str] = None
    completed_by_gid: Optional[str] = None
    due_on: Optional[str] = None
    due_at: Optional[str] = None
    start_on: Optional[str] = None
    start_at: Optional[str] = None
    assignee_gid: Optional[str] = None
    assignee_section_gid: Optional[str] = None
    created_by_gid: Optional[str] = None
    parent_gid: Optional[str] = None
    num_subtasks: int = 0
    num_likes: int = 0
    is_rendered_as_separator: bool = False
    liked: bool = False
    permalink_url: Optional[str] = None
    created_at: str
    modified_at: str


class TaskProject(BaseModel):
    """Association between task and project."""
    task_gid: str
    project_gid: str
    section_gid: Optional[str] = None
    position: int = 0


class TaskDependency(AsanaEntity):
    """Dependency between tasks."""
    task_gid: str
    dependency_gid: str


class TaskFollower(BaseModel):
    """User following a task."""
    task_gid: str
    user_gid: str


# =============================================================================
# COMMENTS AND ACTIVITY
# =============================================================================

class Story(AsanaEntity):
    """Comment or activity on a task."""
    resource_subtype: StoryResourceSubtype
    text: Optional[str] = None
    html_text: Optional[str] = None
    is_pinned: bool = False
    is_edited: bool = False
    target_gid: str  # Task GID
    created_by_gid: Optional[str] = None
    created_at: str


# =============================================================================
# CUSTOM FIELDS
# =============================================================================

class CustomField(AsanaEntity):
    """Custom field definition."""
    name: str
    description: Optional[str] = None
    resource_subtype: CustomFieldType
    is_global_to_workspace: bool = False
    workspace_gid: str
    precision: Optional[int] = None
    format: Optional[str] = None
    currency_code: Optional[str] = None
    created_at: str


class CustomFieldEnumOption(AsanaEntity):
    """Enum option for custom field."""
    custom_field_gid: str
    name: str
    color: Optional[str] = None
    enabled: bool = True
    position: int = 0


class ProjectCustomFieldSetting(AsanaEntity):
    """Custom field enabled for a project."""
    project_gid: str
    custom_field_gid: str
    is_important: bool = False
    position: int = 0


class TaskCustomFieldValue(AsanaEntity):
    """Value of custom field on a task."""
    task_gid: str
    custom_field_gid: str
    text_value: Optional[str] = None
    number_value: Optional[float] = None
    enum_value_gid: Optional[str] = None
    date_value: Optional[str] = None
    display_value: Optional[str] = None


# =============================================================================
# TAGS
# =============================================================================

class Tag(AsanaEntity):
    """Tag for labeling tasks."""
    name: str
    color: Optional[str] = None
    notes: Optional[str] = None
    workspace_gid: str
    created_by_gid: Optional[str] = None
    created_at: str


class TaskTag(BaseModel):
    """Association between task and tag."""
    task_gid: str
    tag_gid: str


# =============================================================================
# ATTACHMENTS
# =============================================================================

class Attachment(AsanaEntity):
    """File attachment on a task."""
    name: str
    resource_subtype: AttachmentSubtype = AttachmentSubtype.ASANA
    host: Optional[str] = None
    parent_gid: str  # Task GID
    download_url: Optional[str] = None
    view_url: Optional[str] = None
    permanent_url: Optional[str] = None
    size: Optional[int] = None
    created_at: str


# =============================================================================
# PORTFOLIOS
# =============================================================================

class Portfolio(AsanaEntity):
    """Portfolio of projects."""
    name: str
    color: Optional[str] = None
    workspace_gid: str
    owner_gid: Optional[str] = None
    created_by_gid: Optional[str] = None
    due_on: Optional[str] = None
    start_on: Optional[str] = None
    created_at: str
    modified_at: str


class PortfolioItem(BaseModel):
    """Project in a portfolio."""
    portfolio_gid: str
    project_gid: str
    position: int = 0


# =============================================================================
# GOALS
# =============================================================================

class Goal(AsanaEntity):
    """Goal for OKR tracking."""
    name: str
    notes: Optional[str] = None
    html_notes: Optional[str] = None
    workspace_gid: str
    team_gid: Optional[str] = None
    owner_gid: Optional[str] = None
    time_period: Optional[str] = None
    due_on: Optional[str] = None
    start_on: Optional[str] = None
    status: GoalStatus = GoalStatus.ON_TRACK
    current_status_update_gid: Optional[str] = None
    created_at: str
    modified_at: str

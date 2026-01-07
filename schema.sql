-- =============================================================================
-- Asana RL Environment Seed Data - SQLite Schema
-- =============================================================================
-- This schema models a realistic Asana workspace with all core entities.
-- GIDs follow Asana's format: 16-digit numeric strings
-- Timestamps are stored as ISO 8601 strings (SQLite TEXT)
-- =============================================================================

PRAGMA foreign_keys = ON;

-- =============================================================================
-- CORE ENTITIES
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Workspaces / Organizations
-- -----------------------------------------------------------------------------
-- Top-level container. Organizations are workspaces with verified email domains.
CREATE TABLE workspaces (
    gid TEXT PRIMARY KEY,                          -- Asana GID (16-digit numeric string)
    name TEXT NOT NULL,                            -- Organization name
    is_organization BOOLEAN DEFAULT 1,             -- True for organizations (vs personal workspaces)
    email_domains TEXT,                            -- JSON array of verified email domains
    created_at TEXT NOT NULL,                      -- ISO 8601 timestamp
    
    CHECK (length(gid) >= 10 AND length(gid) <= 20)
);

CREATE INDEX idx_workspaces_name ON workspaces(name);

-- -----------------------------------------------------------------------------
-- Teams
-- -----------------------------------------------------------------------------
-- Groups of users within a workspace who collaborate on projects
CREATE TABLE teams (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    html_description TEXT,
    workspace_gid TEXT NOT NULL REFERENCES workspaces(gid) ON DELETE CASCADE,
    visibility TEXT DEFAULT 'secret',              -- 'secret', 'request_to_join', 'public'
    created_at TEXT NOT NULL,
    
    CHECK (visibility IN ('secret', 'request_to_join', 'public'))
);

CREATE INDEX idx_teams_workspace ON teams(workspace_gid);
CREATE INDEX idx_teams_name ON teams(name);

-- -----------------------------------------------------------------------------
-- Users
-- -----------------------------------------------------------------------------
-- Members of the workspace with profiles
CREATE TABLE users (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,                            -- Full display name
    email TEXT UNIQUE NOT NULL,
    photo_url TEXT,                                -- Profile photo URL (can be NULL)
    workspace_gid TEXT NOT NULL REFERENCES workspaces(gid) ON DELETE CASCADE,
    job_title TEXT,                                -- Role/title in company
    department TEXT,                               -- Department name
    is_active BOOLEAN DEFAULT 1,                   -- Whether account is active
    created_at TEXT NOT NULL
);

CREATE INDEX idx_users_workspace ON users(workspace_gid);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_department ON users(department);
CREATE INDEX idx_users_active ON users(is_active);

-- -----------------------------------------------------------------------------
-- Team Memberships
-- -----------------------------------------------------------------------------
-- Many-to-many relationship between users and teams
CREATE TABLE team_memberships (
    gid TEXT PRIMARY KEY,
    user_gid TEXT NOT NULL REFERENCES users(gid) ON DELETE CASCADE,
    team_gid TEXT NOT NULL REFERENCES teams(gid) ON DELETE CASCADE,
    is_admin BOOLEAN DEFAULT 0,                    -- Team admin status
    is_guest BOOLEAN DEFAULT 0,                    -- Guest vs full member
    created_at TEXT NOT NULL,
    
    UNIQUE (user_gid, team_gid)
);

CREATE INDEX idx_team_memberships_user ON team_memberships(user_gid);
CREATE INDEX idx_team_memberships_team ON team_memberships(team_gid);

-- -----------------------------------------------------------------------------
-- Projects
-- -----------------------------------------------------------------------------
-- A collection of tasks organized around a goal, initiative, or workstream
CREATE TABLE projects (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    notes TEXT,                                    -- Plain text description
    html_notes TEXT,                               -- Rich text description
    archived BOOLEAN DEFAULT 0,
    color TEXT,                                    -- UI color: 'light-green', 'blue', etc.
    icon TEXT,                                     -- Icon identifier
    default_view TEXT DEFAULT 'list',              -- 'list', 'board', 'calendar', 'timeline'
    due_on TEXT,                                   -- Project deadline (date only)
    start_on TEXT,                                 -- Project start date
    workspace_gid TEXT NOT NULL REFERENCES workspaces(gid) ON DELETE CASCADE,
    team_gid TEXT REFERENCES teams(gid) ON DELETE SET NULL,
    owner_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    created_by_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    privacy_setting TEXT DEFAULT 'public_to_workspace', -- 'public_to_workspace', 'private_to_team', 'private'
    created_at TEXT NOT NULL,
    modified_at TEXT NOT NULL,
    
    CHECK (default_view IN ('list', 'board', 'calendar', 'timeline')),
    CHECK (privacy_setting IN ('public_to_workspace', 'private_to_team', 'private'))
);

CREATE INDEX idx_projects_workspace ON projects(workspace_gid);
CREATE INDEX idx_projects_team ON projects(team_gid);
CREATE INDEX idx_projects_owner ON projects(owner_gid);
CREATE INDEX idx_projects_archived ON projects(archived);

-- -----------------------------------------------------------------------------
-- Project Memberships
-- -----------------------------------------------------------------------------
-- Users who are members/followers of a project
CREATE TABLE project_memberships (
    gid TEXT PRIMARY KEY,
    user_gid TEXT NOT NULL REFERENCES users(gid) ON DELETE CASCADE,
    project_gid TEXT NOT NULL REFERENCES projects(gid) ON DELETE CASCADE,
    is_owner BOOLEAN DEFAULT 0,
    access_level TEXT DEFAULT 'editor',            -- 'editor', 'commenter', 'viewer'
    created_at TEXT NOT NULL,
    
    UNIQUE (user_gid, project_gid),
    CHECK (access_level IN ('editor', 'commenter', 'viewer'))
);

CREATE INDEX idx_project_memberships_user ON project_memberships(user_gid);
CREATE INDEX idx_project_memberships_project ON project_memberships(project_gid);

-- -----------------------------------------------------------------------------
-- Sections
-- -----------------------------------------------------------------------------
-- Subdivisions within a project (e.g., "To Do", "In Progress", "Done")
CREATE TABLE sections (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    project_gid TEXT NOT NULL REFERENCES projects(gid) ON DELETE CASCADE,
    position INTEGER NOT NULL DEFAULT 0,           -- Order within project (0-indexed)
    created_at TEXT NOT NULL
);

CREATE INDEX idx_sections_project ON sections(project_gid);
CREATE INDEX idx_sections_position ON sections(project_gid, position);

-- =============================================================================
-- TASKS AND SUBTASKS
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Tasks
-- -----------------------------------------------------------------------------
-- The fundamental unit of work
CREATE TABLE tasks (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    notes TEXT,                                    -- Plain text description
    html_notes TEXT,                               -- Rich text description
    resource_subtype TEXT DEFAULT 'default_task',  -- 'default_task', 'milestone', 'approval'
    completed BOOLEAN DEFAULT 0,
    completed_at TEXT,                             -- When task was completed
    completed_by_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    due_on TEXT,                                   -- Due date (date only, no time)
    due_at TEXT,                                   -- Due datetime (with time)
    start_on TEXT,                                 -- Start date
    start_at TEXT,                                 -- Start datetime
    assignee_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    assignee_section_gid TEXT,                     -- For My Tasks sections
    created_by_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    parent_gid TEXT REFERENCES tasks(gid) ON DELETE CASCADE,  -- NULL for top-level tasks
    num_subtasks INTEGER DEFAULT 0,                -- Cached count of subtasks
    num_likes INTEGER DEFAULT 0,                   -- Number of likes on task
    is_rendered_as_separator BOOLEAN DEFAULT 0,   -- Section separator in list view
    liked BOOLEAN DEFAULT 0,                       -- Whether current user liked (for simulation)
    permalink_url TEXT,                            -- Full URL to task
    created_at TEXT NOT NULL,
    modified_at TEXT NOT NULL,
    
    CHECK (resource_subtype IN ('default_task', 'milestone', 'approval')),
    -- Ensure temporal consistency
    CHECK (completed_at IS NULL OR completed_at >= created_at),
    CHECK (start_on IS NULL OR due_on IS NULL OR start_on <= due_on)
);

CREATE INDEX idx_tasks_assignee ON tasks(assignee_gid);
CREATE INDEX idx_tasks_completed ON tasks(completed);
CREATE INDEX idx_tasks_due_on ON tasks(due_on);
CREATE INDEX idx_tasks_parent ON tasks(parent_gid);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
CREATE INDEX idx_tasks_created_by ON tasks(created_by_gid);

-- -----------------------------------------------------------------------------
-- Task-Project Associations
-- -----------------------------------------------------------------------------
-- Tasks can belong to multiple projects (multi-homing)
CREATE TABLE task_projects (
    task_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE,
    project_gid TEXT NOT NULL REFERENCES projects(gid) ON DELETE CASCADE,
    section_gid TEXT REFERENCES sections(gid) ON DELETE SET NULL,
    position INTEGER DEFAULT 0,                    -- Order within section
    
    PRIMARY KEY (task_gid, project_gid)
);

CREATE INDEX idx_task_projects_project ON task_projects(project_gid);
CREATE INDEX idx_task_projects_section ON task_projects(section_gid);

-- -----------------------------------------------------------------------------
-- Task Dependencies
-- -----------------------------------------------------------------------------
-- Tasks can depend on other tasks
CREATE TABLE task_dependencies (
    gid TEXT PRIMARY KEY,
    task_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE,       -- The dependent task
    dependency_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE, -- The task it depends on
    
    UNIQUE (task_gid, dependency_gid),
    CHECK (task_gid != dependency_gid)
);

CREATE INDEX idx_task_dependencies_task ON task_dependencies(task_gid);
CREATE INDEX idx_task_dependencies_dependency ON task_dependencies(dependency_gid);

-- -----------------------------------------------------------------------------
-- Task Followers
-- -----------------------------------------------------------------------------
-- Users following a task for updates
CREATE TABLE task_followers (
    task_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE,
    user_gid TEXT NOT NULL REFERENCES users(gid) ON DELETE CASCADE,
    
    PRIMARY KEY (task_gid, user_gid)
);

CREATE INDEX idx_task_followers_user ON task_followers(user_gid);

-- =============================================================================
-- COMMENTS AND ACTIVITY
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Stories (Comments and Activity)
-- -----------------------------------------------------------------------------
-- Activity feed items on tasks (comments, system events, etc.)
CREATE TABLE stories (
    gid TEXT PRIMARY KEY,
    resource_subtype TEXT NOT NULL,                -- 'comment_added', 'assigned', 'due_date_changed', etc.
    text TEXT,                                     -- Plain text content
    html_text TEXT,                                -- Rich text content
    is_pinned BOOLEAN DEFAULT 0,
    is_edited BOOLEAN DEFAULT 0,
    target_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE,  -- The task this story belongs to
    created_by_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    created_at TEXT NOT NULL,
    
    CHECK (resource_subtype IN (
        'comment_added',
        'assigned',
        'unassigned', 
        'due_date_changed',
        'section_changed',
        'added_to_project',
        'removed_from_project',
        'marked_complete',
        'marked_incomplete',
        'liked',
        'attachment_added',
        'enum_custom_field_changed',
        'text_custom_field_changed',
        'number_custom_field_changed'
    ))
);

CREATE INDEX idx_stories_target ON stories(target_gid);
CREATE INDEX idx_stories_created_by ON stories(created_by_gid);
CREATE INDEX idx_stories_created_at ON stories(created_at);
CREATE INDEX idx_stories_subtype ON stories(resource_subtype);

-- =============================================================================
-- CUSTOM FIELDS
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Custom Field Definitions
-- -----------------------------------------------------------------------------
-- User-defined fields for tracking additional metadata
CREATE TABLE custom_fields (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    resource_subtype TEXT NOT NULL,                -- 'text', 'number', 'enum', 'multi_enum', 'date', 'people'
    is_global_to_workspace BOOLEAN DEFAULT 0,
    workspace_gid TEXT NOT NULL REFERENCES workspaces(gid) ON DELETE CASCADE,
    precision INTEGER,                             -- Decimal places for number fields
    format TEXT,                                   -- 'none', 'percentage', 'currency'
    currency_code TEXT,                            -- ISO 4217 code if currency
    created_at TEXT NOT NULL,
    
    CHECK (resource_subtype IN ('text', 'number', 'enum', 'multi_enum', 'date', 'people'))
);

CREATE INDEX idx_custom_fields_workspace ON custom_fields(workspace_gid);
CREATE INDEX idx_custom_fields_name ON custom_fields(name);

-- -----------------------------------------------------------------------------
-- Custom Field Enum Options
-- -----------------------------------------------------------------------------
-- Available options for enum custom fields
CREATE TABLE custom_field_enum_options (
    gid TEXT PRIMARY KEY,
    custom_field_gid TEXT NOT NULL REFERENCES custom_fields(gid) ON DELETE CASCADE,
    name TEXT NOT NULL,
    color TEXT,                                    -- Display color
    enabled BOOLEAN DEFAULT 1,
    position INTEGER DEFAULT 0
);

CREATE INDEX idx_enum_options_field ON custom_field_enum_options(custom_field_gid);

-- -----------------------------------------------------------------------------
-- Project Custom Field Settings
-- -----------------------------------------------------------------------------
-- Which custom fields are enabled for which projects
CREATE TABLE project_custom_field_settings (
    gid TEXT PRIMARY KEY,
    project_gid TEXT NOT NULL REFERENCES projects(gid) ON DELETE CASCADE,
    custom_field_gid TEXT NOT NULL REFERENCES custom_fields(gid) ON DELETE CASCADE,
    is_important BOOLEAN DEFAULT 0,                -- Shown in list view
    position INTEGER DEFAULT 0,
    
    UNIQUE (project_gid, custom_field_gid)
);

CREATE INDEX idx_project_cf_settings_project ON project_custom_field_settings(project_gid);

-- -----------------------------------------------------------------------------
-- Task Custom Field Values
-- -----------------------------------------------------------------------------
-- Values of custom fields on specific tasks
CREATE TABLE task_custom_field_values (
    gid TEXT PRIMARY KEY,
    task_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE,
    custom_field_gid TEXT NOT NULL REFERENCES custom_fields(gid) ON DELETE CASCADE,
    text_value TEXT,                               -- For text fields
    number_value REAL,                             -- For number fields
    enum_value_gid TEXT REFERENCES custom_field_enum_options(gid) ON DELETE SET NULL,
    date_value TEXT,                               -- For date fields (ISO 8601)
    display_value TEXT,                            -- Formatted display value
    
    UNIQUE (task_gid, custom_field_gid)
);

CREATE INDEX idx_task_cf_values_task ON task_custom_field_values(task_gid);
CREATE INDEX idx_task_cf_values_field ON task_custom_field_values(custom_field_gid);

-- =============================================================================
-- TAGS
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Tags
-- -----------------------------------------------------------------------------
-- Labels that can be applied across projects
CREATE TABLE tags (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    color TEXT,                                    -- Display color
    notes TEXT,
    workspace_gid TEXT NOT NULL REFERENCES workspaces(gid) ON DELETE CASCADE,
    created_by_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX idx_tags_workspace ON tags(workspace_gid);
CREATE INDEX idx_tags_name ON tags(name);

-- -----------------------------------------------------------------------------
-- Task-Tag Associations
-- -----------------------------------------------------------------------------
CREATE TABLE task_tags (
    task_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE,
    tag_gid TEXT NOT NULL REFERENCES tags(gid) ON DELETE CASCADE,
    
    PRIMARY KEY (task_gid, tag_gid)
);

CREATE INDEX idx_task_tags_tag ON task_tags(tag_gid);

-- =============================================================================
-- ATTACHMENTS
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Attachments
-- -----------------------------------------------------------------------------
-- Files attached to tasks
CREATE TABLE attachments (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,                            -- Filename
    resource_subtype TEXT DEFAULT 'asana',         -- 'asana', 'dropbox', 'gdrive', 'onedrive', 'box', 'vimeo', 'external'
    host TEXT,                                     -- Hostname for external attachments
    parent_gid TEXT NOT NULL REFERENCES tasks(gid) ON DELETE CASCADE,  -- Task this is attached to
    download_url TEXT,                             -- Download URL (may expire)
    view_url TEXT,                                 -- Permanent view URL
    permanent_url TEXT,                            -- Permanent URL
    size INTEGER,                                  -- File size in bytes
    created_at TEXT NOT NULL,
    
    CHECK (resource_subtype IN ('asana', 'dropbox', 'gdrive', 'onedrive', 'box', 'vimeo', 'external'))
);

CREATE INDEX idx_attachments_parent ON attachments(parent_gid);
CREATE INDEX idx_attachments_created_at ON attachments(created_at);

-- =============================================================================
-- PORTFOLIOS (Optional - for larger organizations)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Portfolios
-- -----------------------------------------------------------------------------
-- Collections of projects for strategic planning
CREATE TABLE portfolios (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    color TEXT,
    workspace_gid TEXT NOT NULL REFERENCES workspaces(gid) ON DELETE CASCADE,
    owner_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    created_by_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    due_on TEXT,
    start_on TEXT,
    created_at TEXT NOT NULL,
    modified_at TEXT NOT NULL
);

CREATE INDEX idx_portfolios_workspace ON portfolios(workspace_gid);
CREATE INDEX idx_portfolios_owner ON portfolios(owner_gid);

-- -----------------------------------------------------------------------------
-- Portfolio-Project Associations
-- -----------------------------------------------------------------------------
CREATE TABLE portfolio_items (
    portfolio_gid TEXT NOT NULL REFERENCES portfolios(gid) ON DELETE CASCADE,
    project_gid TEXT NOT NULL REFERENCES projects(gid) ON DELETE CASCADE,
    position INTEGER DEFAULT 0,
    
    PRIMARY KEY (portfolio_gid, project_gid)
);

CREATE INDEX idx_portfolio_items_project ON portfolio_items(project_gid);

-- =============================================================================
-- GOALS (Optional - for OKR tracking)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Goals
-- -----------------------------------------------------------------------------
CREATE TABLE goals (
    gid TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    notes TEXT,
    html_notes TEXT,
    workspace_gid TEXT NOT NULL REFERENCES workspaces(gid) ON DELETE CASCADE,
    team_gid TEXT REFERENCES teams(gid) ON DELETE SET NULL,
    owner_gid TEXT REFERENCES users(gid) ON DELETE SET NULL,
    time_period TEXT,                              -- 'Q1 2026', 'H1 2026', etc.
    due_on TEXT,
    start_on TEXT,
    status TEXT DEFAULT 'on_track',                -- 'on_track', 'at_risk', 'off_track', 'achieved', 'dropped'
    current_status_update_gid TEXT,
    created_at TEXT NOT NULL,
    modified_at TEXT NOT NULL,
    
    CHECK (status IN ('on_track', 'at_risk', 'off_track', 'achieved', 'dropped'))
);

CREATE INDEX idx_goals_workspace ON goals(workspace_gid);
CREATE INDEX idx_goals_team ON goals(team_gid);
CREATE INDEX idx_goals_owner ON goals(owner_gid);

-- =============================================================================
-- VIEWS / STATISTICS (Materialized data for quick lookups)
-- =============================================================================

-- View: Project statistics
CREATE VIEW v_project_stats AS
SELECT 
    p.gid AS project_gid,
    p.name AS project_name,
    COUNT(DISTINCT tp.task_gid) AS total_tasks,
    COUNT(DISTINCT CASE WHEN t.completed = 1 THEN t.gid END) AS completed_tasks,
    COUNT(DISTINCT CASE WHEN t.completed = 0 AND t.due_on < date('now') THEN t.gid END) AS overdue_tasks,
    COUNT(DISTINCT CASE WHEN t.assignee_gid IS NULL AND t.completed = 0 THEN t.gid END) AS unassigned_tasks
FROM projects p
LEFT JOIN task_projects tp ON p.gid = tp.project_gid
LEFT JOIN tasks t ON tp.task_gid = t.gid AND t.parent_gid IS NULL
GROUP BY p.gid, p.name;

-- View: User workload
CREATE VIEW v_user_workload AS
SELECT 
    u.gid AS user_gid,
    u.name AS user_name,
    u.department,
    COUNT(DISTINCT CASE WHEN t.completed = 0 THEN t.gid END) AS open_tasks,
    COUNT(DISTINCT CASE WHEN t.completed = 0 AND t.due_on < date('now') THEN t.gid END) AS overdue_tasks,
    COUNT(DISTINCT CASE WHEN t.completed = 1 THEN t.gid END) AS completed_tasks_30d
FROM users u
LEFT JOIN tasks t ON u.gid = t.assignee_gid 
    AND (t.completed = 0 OR t.completed_at >= date('now', '-30 days'))
GROUP BY u.gid, u.name, u.department;

-- View: Team activity
CREATE VIEW v_team_activity AS
SELECT 
    tm.team_gid,
    te.name AS team_name,
    COUNT(DISTINCT tm.user_gid) AS member_count,
    COUNT(DISTINCT p.gid) AS project_count,
    COUNT(DISTINCT CASE WHEN p.archived = 0 THEN p.gid END) AS active_project_count
FROM team_memberships tm
JOIN teams te ON tm.team_gid = te.gid
LEFT JOIN projects p ON te.gid = p.team_gid
GROUP BY tm.team_gid, te.name;

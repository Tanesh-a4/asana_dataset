"""
Project generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional

from .base import BaseGenerator
from ..models import Project, ProjectMembership, ProjectView, ProjectPrivacy, ASANA_COLORS
from ..scrapers import get_company_names, get_project_templates
from ..utils import generate_timestamp, generate_date


# Project types and their characteristics
PROJECT_TYPES = {
    "sprint": {
        "views": [ProjectView.BOARD, ProjectView.LIST],
        "duration_days": (14, 21),
        "archived_rate": 0.3,
    },
    "bug_tracking": {
        "views": [ProjectView.LIST, ProjectView.BOARD],
        "duration_days": (90, 180),
        "archived_rate": 0.1,
    },
    "marketing_campaign": {
        "views": [ProjectView.TIMELINE, ProjectView.CALENDAR],
        "duration_days": (30, 90),
        "archived_rate": 0.4,
    },
    "product_launch": {
        "views": [ProjectView.TIMELINE, ProjectView.LIST],
        "duration_days": (60, 120),
        "archived_rate": 0.5,
    },
    "onboarding": {
        "views": [ProjectView.LIST, ProjectView.BOARD],
        "duration_days": (30, 60),
        "archived_rate": 0.2,
    },
    "quarterly_planning": {
        "views": [ProjectView.LIST],
        "duration_days": (90, 90),
        "archived_rate": 0.6,
    },
    "operations": {
        "views": [ProjectView.LIST, ProjectView.BOARD],
        "duration_days": (365, 365),
        "archived_rate": 0.1,
    },
}


class ProjectGenerator(BaseGenerator):
    """Generates projects for teams."""
    
    def generate(
        self,
        workspace_gid: str,
        teams: List[Tuple[str, str]],  # (team_gid, team_name)
        team_users: Dict[str, List[str]],  # team_gid -> [user_gids]
        **kwargs
    ) -> Tuple[List[Project], List[ProjectMembership]]:
        """
        Generate projects for teams.
        
        Args:
            workspace_gid: Workspace GID
            teams: List of (team_gid, team_name) tuples
            team_users: Dict mapping team_gid to list of user_gids
            
        Returns:
            Tuple of (projects list, project_memberships list)
        """
        projects = []
        memberships = []
        
        company_scraper = get_company_names(self.settings.cache_dir)
        template_scraper = get_project_templates(self.settings.cache_dir)
        
        history_start = datetime.now() - timedelta(days=self.settings.history_months * 30)
        
        # Determine project count per team
        for team_gid, team_name in teams:
            num_projects = random.randint(
                self.settings.projects_per_team_min,
                self.settings.projects_per_team_max
            )
            
            department = self._get_department(team_name)
            
            for i in range(num_projects):
                # Select project type based on department
                project_type = self._select_project_type(department)
                type_config = PROJECT_TYPES.get(project_type, PROJECT_TYPES["operations"])
                
                # Generate project name
                project_name = company_scraper.get_project_name(
                    department=department,
                    year=datetime.now().year,
                    quarter=(datetime.now().month - 1) // 3 + 1
                )
                
                # Project dates
                created_at = generate_timestamp(
                    base_date=history_start,
                    days_offset_min=0,
                    days_offset_max=self.settings.history_months * 30
                )
                created_datetime = datetime.fromisoformat(created_at.replace("Z", "+00:00").replace(".000+00:00", ""))
                
                # Start and due dates
                duration = random.randint(*type_config["duration_days"])
                start_on = created_datetime.strftime("%Y-%m-%d")
                due_on = (created_datetime + timedelta(days=duration)).strftime("%Y-%m-%d")
                
                # Modified at
                modified_at = generate_timestamp(
                    base_date=created_datetime,
                    days_offset_min=0,
                    days_offset_max=min(duration, (datetime.now() - created_datetime).days)
                )
                
                # Archived status
                is_archived = random.random() < type_config["archived_rate"]
                if datetime.fromisoformat(due_on) > datetime.now():
                    is_archived = False  # Can't archive future projects
                
                # Project owner
                users_in_team = team_users.get(team_gid, [])
                owner_gid = random.choice(users_in_team) if users_in_team else None
                
                # Select view and color
                default_view = random.choice(type_config["views"])
                color = random.choice([c for c in ASANA_COLORS if c is not None])
                
                project = Project(
                    gid=self.generate_gid(),
                    name=project_name,
                    notes=f"Project for {team_name} - {project_type.replace('_', ' ').title()}",
                    html_notes=f"<body>Project for {team_name} - {project_type.replace('_', ' ').title()}</body>",
                    archived=is_archived,
                    color=color,
                    icon=None,
                    default_view=default_view,
                    due_on=due_on,
                    start_on=start_on,
                    workspace_gid=workspace_gid,
                    team_gid=team_gid,
                    owner_gid=owner_gid,
                    created_by_gid=owner_gid,
                    privacy_setting=ProjectPrivacy.PRIVATE_TO_TEAM,
                    created_at=created_at,
                    modified_at=modified_at
                )
                projects.append(project)
                
                # Create project memberships for team users
                for user_gid in users_in_team[:min(len(users_in_team), random.randint(3, 15))]:
                    is_owner = user_gid == owner_gid
                    membership = ProjectMembership(
                        gid=self.generate_gid(),
                        user_gid=user_gid,
                        project_gid=project.gid,
                        is_owner=is_owner,
                        access_level="editor",
                        created_at=created_at
                    )
                    memberships.append(membership)
        
        # Insert projects
        project_records = [
            (
                p.gid, p.name, p.notes, p.html_notes, p.archived, p.color,
                p.icon, p.default_view.value if hasattr(p.default_view, 'value') else p.default_view,
                p.due_on, p.start_on, p.workspace_gid, p.team_gid,
                p.owner_gid, p.created_by_gid,
                p.privacy_setting.value if hasattr(p.privacy_setting, 'value') else p.privacy_setting,
                p.created_at, p.modified_at
            )
            for p in projects
        ]
        self.insert_batch(
            table="projects",
            columns=["gid", "name", "notes", "html_notes", "archived", "color",
                    "icon", "default_view", "due_on", "start_on", "workspace_gid",
                    "team_gid", "owner_gid", "created_by_gid", "privacy_setting",
                    "created_at", "modified_at"],
            records=project_records
        )
        
        # Insert memberships
        membership_records = [
            (m.gid, m.user_gid, m.project_gid, m.is_owner, m.access_level, m.created_at)
            for m in memberships
        ]
        self.insert_batch(
            table="project_memberships",
            columns=["gid", "user_gid", "project_gid", "is_owner", "access_level", "created_at"],
            records=membership_records
        )
        
        self.generated_count = len(projects)
        return projects, memberships
    
    def _get_department(self, team_name: str) -> str:
        """Get department from team name."""
        team_lower = team_name.lower()
        
        if any(w in team_lower for w in ["engineering", "platform", "frontend", "backend", "mobile", "infrastructure", "sre", "security", "data", "ml", "qa"]):
            return "engineering"
        elif any(w in team_lower for w in ["product", "design", "ux"]):
            return "product"
        elif any(w in team_lower for w in ["marketing", "brand", "content", "demand", "growth"]):
            return "marketing"
        elif any(w in team_lower for w in ["sales", "account", "sdr", "revenue"]):
            return "sales"
        elif any(w in team_lower for w in ["success", "support", "onboarding"]):
            return "customer"
        else:
            return "operations"
    
    def _select_project_type(self, department: str) -> str:
        """Select appropriate project type for department."""
        type_weights = {
            "engineering": {
                "sprint": 0.4,
                "bug_tracking": 0.3,
                "product_launch": 0.2,
                "operations": 0.1,
            },
            "product": {
                "sprint": 0.3,
                "product_launch": 0.4,
                "quarterly_planning": 0.2,
                "operations": 0.1,
            },
            "marketing": {
                "marketing_campaign": 0.5,
                "product_launch": 0.2,
                "quarterly_planning": 0.2,
                "operations": 0.1,
            },
            "sales": {
                "quarterly_planning": 0.3,
                "operations": 0.4,
                "onboarding": 0.3,
            },
            "customer": {
                "onboarding": 0.4,
                "operations": 0.4,
                "quarterly_planning": 0.2,
            },
            "operations": {
                "operations": 0.5,
                "quarterly_planning": 0.3,
                "onboarding": 0.2,
            },
        }
        
        weights = type_weights.get(department, type_weights["operations"])
        types = list(weights.keys())
        probs = list(weights.values())
        
        return random.choices(types, weights=probs)[0]

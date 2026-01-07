"""
Team generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict

from .base import BaseGenerator
from ..models import Team, TeamVisibility
from ..scrapers import get_company_names
from ..utils import generate_timestamp, generate_team_sizes


# Department structure for a typical B2B SaaS company
DEPARTMENT_STRUCTURE = {
    "Engineering": {
        "weight": 0.35,  # 35% of company
        "sub_teams": [
            "Platform Engineering",
            "Frontend Engineering", 
            "Backend Engineering",
            "Mobile Engineering",
            "Infrastructure",
            "Site Reliability",
            "Security Engineering",
            "Data Engineering",
            "ML/AI",
            "Quality Assurance",
            "Developer Experience",
        ],
    },
    "Product": {
        "weight": 0.10,
        "sub_teams": [
            "Product Management",
            "Product Design",
            "UX Research",
            "Product Analytics",
            "Product Operations",
        ],
    },
    "Marketing": {
        "weight": 0.12,
        "sub_teams": [
            "Brand Marketing",
            "Content Marketing",
            "Demand Generation",
            "Product Marketing",
            "Growth Marketing",
            "Field Marketing",
            "Marketing Operations",
            "Communications",
        ],
    },
    "Sales": {
        "weight": 0.18,
        "sub_teams": [
            "Enterprise Sales",
            "Mid-Market Sales",
            "SMB Sales",
            "Sales Development",
            "Solutions Engineering",
            "Sales Operations",
            "Revenue Operations",
            "Partnerships",
        ],
    },
    "Customer Success": {
        "weight": 0.10,
        "sub_teams": [
            "Customer Success Management",
            "Customer Support",
            "Technical Support",
            "Customer Onboarding",
            "Customer Education",
            "Professional Services",
        ],
    },
    "Operations": {
        "weight": 0.15,
        "sub_teams": [
            "Finance",
            "Legal",
            "Human Resources",
            "People Operations",
            "Recruiting",
            "IT Operations",
            "Workplace",
            "Business Operations",
            "Strategy",
        ],
    },
}


class TeamGenerator(BaseGenerator):
    """Generates teams based on company structure."""
    
    def generate(
        self,
        workspace_gid: str,
        **kwargs
    ) -> List[Team]:
        """
        Generate teams for the workspace.
        
        Args:
            workspace_gid: The workspace GID to create teams in
            
        Returns:
            List of generated Team objects
        """
        teams = []
        company_scraper = get_company_names(self.settings.cache_dir)
        
        # Calculate number of teams per department
        total_employees = self.settings.employee_count
        history_start = datetime.now() - timedelta(days=self.settings.history_months * 30)
        
        for dept_name, dept_info in DEPARTMENT_STRUCTURE.items():
            dept_employees = int(total_employees * dept_info["weight"])
            
            # Determine how many sub-teams to create
            # Larger departments get more teams
            num_teams = min(len(dept_info["sub_teams"]), max(2, dept_employees // 50))
            selected_teams = random.sample(dept_info["sub_teams"], num_teams)
            
            for team_name in selected_teams:
                # Team creation date - sometime in the past
                created_at = generate_timestamp(
                    base_date=history_start,
                    days_offset_min=-365,
                    days_offset_max=-30
                )
                
                team = Team(
                    gid=self.generate_gid(),
                    name=team_name,
                    description=f"The {team_name} team at {self.settings.workspace_name}",
                    html_description=f"<body>The {team_name} team at {self.settings.workspace_name}</body>",
                    workspace_gid=workspace_gid,
                    visibility=TeamVisibility.SECRET,  # Most teams are private
                    created_at=created_at
                )
                teams.append(team)
        
        # Insert into database
        records = [
            (
                team.gid,
                team.name,
                team.description,
                team.html_description,
                team.workspace_gid,
                team.visibility.value if hasattr(team.visibility, 'value') else team.visibility,
                team.created_at
            )
            for team in teams
        ]
        
        self.insert_batch(
            table="teams",
            columns=["gid", "name", "description", "html_description", "workspace_gid", "visibility", "created_at"],
            records=records
        )
        
        self.generated_count = len(teams)
        return teams
    
    def get_department_for_team(self, team_name: str) -> str:
        """Get the department a team belongs to."""
        for dept_name, dept_info in DEPARTMENT_STRUCTURE.items():
            if team_name in dept_info["sub_teams"]:
                return dept_name
        return "Operations"  # Default

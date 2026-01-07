"""
User generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Set, Tuple

from .base import BaseGenerator
from ..models import User, TeamMembership
from ..scrapers import get_name_generator
from ..utils import generate_timestamp


# Job titles by department
JOB_TITLES = {
    "Engineering": [
        "Software Engineer", "Senior Software Engineer", "Staff Engineer",
        "Principal Engineer", "Engineering Manager", "Senior Engineering Manager",
        "Director of Engineering", "VP of Engineering", "CTO",
        "DevOps Engineer", "Site Reliability Engineer", "Security Engineer",
        "Data Engineer", "ML Engineer", "QA Engineer", "Mobile Engineer",
    ],
    "Product": [
        "Product Manager", "Senior Product Manager", "Principal Product Manager",
        "Group Product Manager", "Director of Product", "VP of Product", "CPO",
        "Product Designer", "Senior Product Designer", "Design Manager",
        "UX Researcher", "Product Analyst",
    ],
    "Marketing": [
        "Marketing Manager", "Senior Marketing Manager", "Marketing Director",
        "VP of Marketing", "CMO", "Content Marketing Manager", "Demand Gen Manager",
        "Growth Marketing Manager", "Product Marketing Manager", "Brand Manager",
        "Marketing Analyst", "Marketing Coordinator",
    ],
    "Sales": [
        "Sales Development Representative", "Account Executive", 
        "Senior Account Executive", "Enterprise Account Executive",
        "Sales Manager", "Regional Sales Director", "VP of Sales", "CRO",
        "Solutions Engineer", "Sales Operations Manager",
    ],
    "Customer Success": [
        "Customer Success Manager", "Senior Customer Success Manager",
        "Customer Success Director", "VP of Customer Success",
        "Support Specialist", "Support Engineer", "Implementation Manager",
        "Customer Education Manager", "Professional Services Consultant",
    ],
    "Operations": [
        "Financial Analyst", "Senior Financial Analyst", "Controller", "CFO",
        "Legal Counsel", "General Counsel", "HR Manager", "HR Director", "CHRO",
        "Recruiter", "Senior Recruiter", "Recruiting Manager",
        "IT Manager", "Operations Manager", "Chief of Staff", "CEO",
    ],
}


class UserGenerator(BaseGenerator):
    """Generates users and team memberships."""
    
    def generate(
        self,
        workspace_gid: str,
        teams: List[Tuple[str, str]],  # List of (team_gid, team_name)
        **kwargs
    ) -> Tuple[List[User], List[TeamMembership]]:
        """
        Generate users and their team memberships.
        
        Args:
            workspace_gid: The workspace GID
            teams: List of (team_gid, team_name) tuples
            
        Returns:
            Tuple of (users list, team_memberships list)
        """
        name_generator = get_name_generator(self.settings.cache_dir)
        
        total_employees = self.settings.employee_count
        users = []
        memberships = []
        
        # Track emails to avoid duplicates
        used_emails: Set[str] = set()
        
        # History start for creation dates
        history_start = datetime.now() - timedelta(days=self.settings.history_months * 30)
        
        # Calculate users per team
        users_per_team = total_employees // len(teams) if teams else total_employees
        remainder = total_employees % len(teams) if teams else 0
        
        team_user_counts = {}
        for i, (team_gid, team_name) in enumerate(teams):
            # Distribute remainder across first teams
            count = users_per_team + (1 if i < remainder else 0)
            # Add some variance
            count = max(5, int(count * random.uniform(0.7, 1.3)))
            team_user_counts[team_gid] = count
        
        # Normalize to match total
        current_total = sum(team_user_counts.values())
        if current_total != total_employees:
            scale = total_employees / current_total
            for team_gid in team_user_counts:
                team_user_counts[team_gid] = max(3, int(team_user_counts[team_gid] * scale))
        
        # Generate users for each team
        for team_gid, team_name in teams:
            count = team_user_counts.get(team_gid, users_per_team)
            department = self._get_department_from_team(team_name)
            
            for _ in range(count):
                # Generate name
                first_name, last_name, full_name = name_generator.get_full_name()
                
                # Generate unique email
                email = self._generate_unique_email(
                    first_name, last_name, 
                    self.settings.company_domain, 
                    used_emails
                )
                used_emails.add(email)
                
                # Get job title
                titles = JOB_TITLES.get(department, JOB_TITLES["Operations"])
                job_title = random.choice(titles)
                
                # User creation date
                created_at = generate_timestamp(
                    base_date=history_start,
                    days_offset_min=-365 * 3,  # Up to 3 years tenure
                    days_offset_max=0
                )
                
                user = User(
                    gid=self.generate_gid(),
                    name=full_name,
                    email=email,
                    photo_url=None,
                    workspace_gid=workspace_gid,
                    job_title=job_title,
                    department=department,
                    is_active=random.random() > 0.02,  # 98% active
                    created_at=created_at
                )
                users.append(user)
                
                # Create team membership
                membership = TeamMembership(
                    gid=self.generate_gid(),
                    user_gid=user.gid,
                    team_gid=team_gid,
                    is_admin=random.random() < 0.1,  # 10% are team admins
                    is_guest=False,
                    created_at=created_at
                )
                memberships.append(membership)
                
                # Some users belong to multiple teams (10%)
                if random.random() < 0.1 and len(teams) > 1:
                    other_teams = [(g, n) for g, n in teams if g != team_gid]
                    if other_teams:
                        extra_team_gid, _ = random.choice(other_teams)
                        extra_membership = TeamMembership(
                            gid=self.generate_gid(),
                            user_gid=user.gid,
                            team_gid=extra_team_gid,
                            is_admin=False,
                            is_guest=False,
                            created_at=created_at
                        )
                        memberships.append(extra_membership)
        
        # Insert users
        user_records = [
            (
                user.gid, user.name, user.email, user.photo_url,
                user.workspace_gid, user.job_title, user.department,
                user.is_active, user.created_at
            )
            for user in users
        ]
        self.insert_batch(
            table="users",
            columns=["gid", "name", "email", "photo_url", "workspace_gid", 
                    "job_title", "department", "is_active", "created_at"],
            records=user_records
        )
        
        # Insert team memberships
        membership_records = [
            (
                m.gid, m.user_gid, m.team_gid, m.is_admin, m.is_guest, m.created_at
            )
            for m in memberships
        ]
        self.insert_batch(
            table="team_memberships",
            columns=["gid", "user_gid", "team_gid", "is_admin", "is_guest", "created_at"],
            records=membership_records
        )
        
        self.generated_count = len(users)
        return users, memberships
    
    def _generate_unique_email(
        self,
        first_name: str,
        last_name: str,
        domain: str,
        used_emails: Set[str]
    ) -> str:
        """Generate a unique email address."""
        patterns = [
            f"{first_name.lower()}.{last_name.lower()}",
            f"{first_name.lower()}{last_name[0].lower()}",
            f"{first_name[0].lower()}{last_name.lower()}",
            f"{first_name.lower()}",
            f"{first_name.lower()}_{last_name.lower()}",
        ]
        
        for pattern in patterns:
            email = f"{pattern}@{domain}"
            if email not in used_emails:
                return email
        
        # Add number suffix
        counter = 1
        base = f"{first_name.lower()}.{last_name.lower()}"
        while True:
            email = f"{base}{counter}@{domain}"
            if email not in used_emails:
                return email
            counter += 1
    
    def _get_department_from_team(self, team_name: str) -> str:
        """Map team name to department."""
        team_lower = team_name.lower()
        
        if any(word in team_lower for word in ["engineering", "platform", "frontend", "backend", "mobile", "infrastructure", "sre", "security", "data", "ml", "ai", "qa", "quality", "developer"]):
            return "Engineering"
        elif any(word in team_lower for word in ["product", "design", "ux", "research"]):
            return "Product"
        elif any(word in team_lower for word in ["marketing", "brand", "content", "demand", "growth", "field", "communication"]):
            return "Marketing"
        elif any(word in team_lower for word in ["sales", "sdr", "account", "solution", "revenue", "partnership"]):
            return "Sales"
        elif any(word in team_lower for word in ["success", "support", "onboarding", "education", "professional", "service"]):
            return "Customer Success"
        else:
            return "Operations"

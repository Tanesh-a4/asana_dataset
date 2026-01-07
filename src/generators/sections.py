"""
Section generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

from .base import BaseGenerator
from ..models import Section
from ..scrapers import get_project_templates
from ..utils import generate_timestamp


class SectionGenerator(BaseGenerator):
    """Generates sections for projects."""
    
    def generate(
        self,
        projects: List[Tuple[str, str, str]],  # (project_gid, project_name, created_at)
        **kwargs
    ) -> Dict[str, List[Section]]:
        """
        Generate sections for projects.
        
        Args:
            projects: List of (project_gid, project_name, created_at) tuples
            
        Returns:
            Dict mapping project_gid to list of sections
        """
        template_scraper = get_project_templates(self.settings.cache_dir)
        
        all_sections: Dict[str, List[Section]] = {}
        records = []
        
        for project_gid, project_name, created_at in projects:
            # Determine project type from name
            project_type = self._infer_project_type(project_name)
            
            # Get section names for this project type
            section_names = template_scraper.get_sections(project_type)
            
            sections = []
            project_created = datetime.fromisoformat(
                created_at.replace("Z", "+00:00").replace(".000+00:00", "")
            )
            
            for position, name in enumerate(section_names):
                # Section created shortly after project
                section_created = generate_timestamp(
                    base_date=project_created,
                    days_offset_min=0,
                    days_offset_max=1
                )
                
                section = Section(
                    gid=self.generate_gid(),
                    name=name,
                    project_gid=project_gid,
                    position=position,
                    created_at=section_created
                )
                sections.append(section)
                
                records.append((
                    section.gid,
                    section.name,
                    section.project_gid,
                    section.position,
                    section.created_at
                ))
            
            all_sections[project_gid] = sections
        
        # Insert all sections
        self.insert_batch(
            table="sections",
            columns=["gid", "name", "project_gid", "position", "created_at"],
            records=records
        )
        
        self.generated_count = len(records)
        return all_sections
    
    def _infer_project_type(self, project_name: str) -> str:
        """Infer project type from project name."""
        name_lower = project_name.lower()
        
        if "sprint" in name_lower:
            return "sprint"
        elif "bug" in name_lower or "fix" in name_lower:
            return "bug_tracking"
        elif "campaign" in name_lower or "marketing" in name_lower:
            return "marketing_campaign"
        elif "launch" in name_lower or "release" in name_lower:
            return "product_launch"
        elif "onboard" in name_lower or "hire" in name_lower:
            return "onboarding"
        elif "planning" in name_lower or "okr" in name_lower or "quarter" in name_lower:
            return "quarterly_planning"
        elif "event" in name_lower:
            return "event"
        elif "customer" in name_lower or "client" in name_lower:
            return "customer_project"
        else:
            return "kanban"

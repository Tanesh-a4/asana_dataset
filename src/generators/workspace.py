"""
Workspace/Organization generator.
"""

import json
from datetime import datetime, timedelta
from typing import List

from .base import BaseGenerator
from ..models import Workspace
from ..utils import generate_timestamp


class WorkspaceGenerator(BaseGenerator):
    """Generates the top-level workspace/organization."""
    
    def generate(self, **kwargs) -> List[Workspace]:
        """
        Generate the organization workspace.
        
        Returns:
            List containing the single workspace
        """
        # Calculate workspace creation date (before history period)
        history_start = datetime.now() - timedelta(days=self.settings.history_months * 30 + 90)
        created_at = generate_timestamp(base_date=history_start, days_offset_min=-365, days_offset_max=-180)
        
        workspace = Workspace(
            gid=self.generate_gid(),
            name=self.settings.workspace_name,
            is_organization=True,
            email_domains=json.dumps([self.settings.company_domain]),
            created_at=created_at
        )
        
        # Insert into database
        self.insert_batch(
            table="workspaces",
            columns=["gid", "name", "is_organization", "email_domains", "created_at"],
            records=[(
                workspace.gid,
                workspace.name,
                workspace.is_organization,
                workspace.email_domains,
                workspace.created_at
            )]
        )
        
        self.generated_count = 1
        return [workspace]

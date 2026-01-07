"""
Tag generator.
"""

import random
from datetime import datetime
from typing import List, Dict, Tuple

from .base import BaseGenerator
from ..models import Tag, TaskTag, ASANA_COLORS
from ..scrapers import get_project_templates
from ..utils import generate_timestamp


class TagGenerator(BaseGenerator):
    """Generates tags and task-tag associations."""
    
    def generate(
        self,
        workspace_gid: str,
        tasks: List[Tuple[str, str]],  # (task_gid, department)
        users: List[str],  # user_gids
        **kwargs
    ) -> Tuple[List[Tag], List[TaskTag]]:
        """
        Generate tags and apply them to tasks.
        
        Args:
            workspace_gid: Workspace GID
            tasks: List of (task_gid, department) tuples
            users: List of user GIDs
            
        Returns:
            Tuple of (tags list, task_tags list)
        """
        template_scraper = get_project_templates(self.settings.cache_dir)
        
        # Get tag templates
        tag_templates = template_scraper.get_tags(count=20)
        
        tags = []
        created_at = generate_timestamp(
            base_date=datetime.now(),
            days_offset_min=-365,
            days_offset_max=-30
        )
        
        # Create tags
        for name, color in tag_templates:
            tag = Tag(
                gid=self.generate_gid(),
                name=name,
                color=color,
                notes=f"Tag for {name} items",
                workspace_gid=workspace_gid,
                created_by_gid=random.choice(users) if users else None,
                created_at=created_at
            )
            tags.append(tag)
        
        # Insert tags
        self.insert_batch(
            table="tags",
            columns=["gid", "name", "color", "notes", "workspace_gid", 
                    "created_by_gid", "created_at"],
            records=[
                (t.gid, t.name, t.color, t.notes, t.workspace_gid,
                 t.created_by_gid, t.created_at)
                for t in tags
            ]
        )
        
        # Apply tags to tasks
        task_tags = []
        
        # Tag affinity by department
        dept_tag_weights = {
            "Engineering": {"bug": 0.3, "feature": 0.25, "technical-debt": 0.15, "api": 0.1, "testing": 0.1},
            "Product": {"feature": 0.3, "design": 0.2, "customer-facing": 0.15},
            "Marketing": {"customer-facing": 0.25, "launch": 0.2, "design": 0.15},
            "Sales": {"customer-facing": 0.3, "urgent": 0.1},
            "Customer Success": {"customer-facing": 0.4, "documentation": 0.2},
            "Operations": {"internal": 0.3, "documentation": 0.2},
        }
        
        # Build tag lookup
        tag_by_name = {t.name: t.gid for t in tags}
        
        for task_gid, department in tasks:
            # Determine if task gets tags (30% of tasks have tags)
            if random.random() > 0.30:
                continue
            
            # Get weighted tags for department
            dept_weights = dept_tag_weights.get(department, {"internal": 0.5})
            
            # Number of tags (1-3)
            num_tags = random.choices([1, 2, 3], weights=[0.6, 0.3, 0.1])[0]
            
            # Select tags
            selected_tags = set()
            
            for _ in range(num_tags):
                # Try department-weighted selection first
                if random.random() < 0.7 and dept_weights:
                    tag_names = list(dept_weights.keys())
                    weights = list(dept_weights.values())
                    selected_name = random.choices(tag_names, weights=weights)[0]
                    if selected_name in tag_by_name:
                        selected_tags.add(tag_by_name[selected_name])
                        continue
                
                # Fall back to random tag
                if tags:
                    selected_tags.add(random.choice(tags).gid)
            
            # Create task-tag associations
            for tag_gid in selected_tags:
                task_tags.append(TaskTag(
                    task_gid=task_gid,
                    tag_gid=tag_gid
                ))
        
        # Insert task-tags
        self.insert_batch(
            table="task_tags",
            columns=["task_gid", "tag_gid"],
            records=[(tt.task_gid, tt.tag_gid) for tt in task_tags]
        )
        
        self.generated_count = len(tags)
        return tags, task_tags

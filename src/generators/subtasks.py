"""
Subtask generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

from .base import BaseGenerator
from ..models import Task, TaskResourceSubtype
from ..scrapers import get_project_templates
from ..utils import generate_timestamp, generate_completion_date


class SubtaskGenerator(BaseGenerator):
    """Generates subtasks for parent tasks."""
    
    def generate(
        self,
        parent_tasks: List[Tuple[str, str, str, bool, str, str]],  # (task_gid, name, created_at, completed, assignee_gid, department)
        **kwargs
    ) -> List[Task]:
        """
        Generate subtasks for parent tasks.
        
        Args:
            parent_tasks: List of (task_gid, name, created_at, completed, assignee_gid, department) tuples
            
        Returns:
            List of subtask Task objects
        """
        template_scraper = get_project_templates(self.settings.cache_dir)
        subtasks = []
        subtask_counts = {}  # Track subtask counts per parent
        
        for task_gid, task_name, created_at, parent_completed, assignee_gid, department in parent_tasks:
            # Determine if this task should have subtasks
            if random.random() > self.settings.subtask_percentage:
                continue
            
            # Number of subtasks
            num_subtasks = random.randint(
                self.settings.subtasks_per_task_min,
                self.settings.subtasks_per_task_max
            )
            
            parent_created = datetime.fromisoformat(
                created_at.replace("Z", "+00:00").replace(".000+00:00", "")
            )
            now = datetime.now()
            
            # Generate subtasks
            for i in range(num_subtasks):
                # Subtask created shortly after parent
                subtask_created = generate_timestamp(
                    base_date=parent_created,
                    days_offset_min=0,
                    days_offset_max=min(7, (now - parent_created).days) if (now - parent_created).days > 0 else 0
                )
                subtask_created_dt = datetime.fromisoformat(
                    subtask_created.replace("Z", "+00:00").replace(".000+00:00", "")
                )
                
                # Generate subtask name
                subtask_name = self._generate_subtask_name(task_name, i + 1)
                
                # Completion - subtasks follow parent completion
                if parent_completed:
                    # If parent is done, most subtasks should be done
                    completed = random.random() < 0.95
                else:
                    # Some subtasks may be done even if parent isn't
                    completed = random.random() < 0.4
                
                completed_at = None
                if completed:
                    completed_at = generate_completion_date(subtask_created_dt)
                
                # Modified at
                modified_at = subtask_created
                if completed and completed_at:
                    modified_at = completed_at
                
                subtask = Task(
                    gid=self.generate_gid(),
                    name=subtask_name,
                    notes=None,
                    html_notes=None,
                    resource_subtype=TaskResourceSubtype.DEFAULT_TASK,
                    completed=completed,
                    completed_at=completed_at,
                    completed_by_gid=assignee_gid if completed else None,
                    due_on=None,  # Subtasks often inherit parent due date
                    due_at=None,
                    start_on=None,
                    start_at=None,
                    assignee_gid=assignee_gid,  # Inherit from parent
                    assignee_section_gid=None,
                    created_by_gid=assignee_gid,
                    parent_gid=task_gid,
                    num_subtasks=0,  # No nested subtasks
                    num_likes=0,
                    is_rendered_as_separator=False,
                    liked=False,
                    permalink_url=None,
                    created_at=subtask_created,
                    modified_at=modified_at
                )
                subtasks.append(subtask)
            
            subtask_counts[task_gid] = num_subtasks
        
        # Insert subtasks
        records = [
            (
                t.gid, t.name, t.notes, t.html_notes,
                t.resource_subtype.value if hasattr(t.resource_subtype, 'value') else t.resource_subtype,
                t.completed, t.completed_at, t.completed_by_gid,
                t.due_on, t.due_at, t.start_on, t.start_at,
                t.assignee_gid, t.assignee_section_gid, t.created_by_gid,
                t.parent_gid, t.num_subtasks, t.num_likes,
                t.is_rendered_as_separator, t.liked, t.permalink_url,
                t.created_at, t.modified_at
            )
            for t in subtasks
        ]
        self.insert_batch(
            table="tasks",
            columns=[
                "gid", "name", "notes", "html_notes", "resource_subtype",
                "completed", "completed_at", "completed_by_gid",
                "due_on", "due_at", "start_on", "start_at",
                "assignee_gid", "assignee_section_gid", "created_by_gid",
                "parent_gid", "num_subtasks", "num_likes",
                "is_rendered_as_separator", "liked", "permalink_url",
                "created_at", "modified_at"
            ],
            records=records
        )
        
        # Update parent task subtask counts
        cursor = self.db.cursor()
        for task_gid, count in subtask_counts.items():
            cursor.execute(
                "UPDATE tasks SET num_subtasks = ? WHERE gid = ?",
                (count, task_gid)
            )
        self.db.commit()
        
        self.generated_count = len(subtasks)
        return subtasks
    
    def _generate_subtask_name(self, parent_name: str, index: int) -> str:
        """Generate a subtask name based on parent task."""
        templates = [
            "Step {}: Research",
            "Step {}: Implementation",
            "Step {}: Testing",
            "Step {}: Documentation",
            "Step {}: Review",
            "Part {}: Setup",
            "Part {}: Core work",
            "Part {}: Validation",
            "Phase {}: Planning",
            "Phase {}: Execution",
            "[ ] Item {}",
            "Subtask {}",
        ]
        
        if index <= 3:
            # First few subtasks have meaningful names
            ordered_names = [
                "Research and planning",
                "Implementation",
                "Testing and validation",
                "Documentation",
                "Review and approval",
                "Deployment",
            ]
            if index <= len(ordered_names):
                return ordered_names[index - 1]
        
        return random.choice(templates).format(index)

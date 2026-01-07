"""
Comment/Story generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple

from .base import BaseGenerator
from ..models import Story, StoryResourceSubtype
from ..utils import generate_timestamp, generate_comment_count


# Comment templates for different contexts
COMMENT_TEMPLATES = {
    "general": [
        "I'll take a look at this today.",
        "Can we discuss this in our next sync?",
        "Updated the status. Making good progress.",
        "Blocked on dependencies - will update when unblocked.",
        "Done! Ready for review.",
        "Left some comments on the PR.",
        "LGTM 👍",
        "This is looking great!",
        "A few questions about the approach...",
        "Pushed an update addressing the feedback.",
        "Moving this to next sprint.",
        "Added more context in the description.",
        "CC'ing @team for visibility",
        "Thanks for the update!",
        "Let me know if you need any help.",
    ],
    "engineering": [
        "Code review complete - approved!",
        "Found a bug in the edge case handling.",
        "Tests are passing now.",
        "Deployed to staging for testing.",
        "Performance looks good - P95 latency unchanged.",
        "Added logging for debugging.",
        "Refactored to improve maintainability.",
        "Need to update the API docs.",
        "Database migration ready.",
        "CI/CD pipeline green ✅",
    ],
    "product": [
        "Updated the PRD with new requirements.",
        "User research insights added.",
        "Wireframes attached for review.",
        "Stakeholder feedback incorporated.",
        "Moving to engineering handoff.",
        "A/B test results look promising.",
        "Feature flag enabled for beta users.",
    ],
    "marketing": [
        "Creative assets uploaded.",
        "Copy approved by legal.",
        "Campaign scheduled for next week.",
        "Social posts drafted.",
        "Email sequence ready for QA.",
        "Analytics tracking confirmed.",
    ],
    "customer": [
        "Customer responded - issue resolved.",
        "Escalated to engineering team.",
        "Provided workaround to customer.",
        "Documentation updated.",
        "Training scheduled with customer.",
        "Follow-up call completed.",
    ],
}


class CommentGenerator(BaseGenerator):
    """Generates comments/stories for tasks."""
    
    def generate(
        self,
        tasks: List[Tuple[str, str, str, str, str]],  # (task_gid, created_at, department, completed, assignee_gid)
        users_by_department: Dict[str, List[str]],  # department -> [user_gids]
        **kwargs
    ) -> List[Story]:
        """
        Generate comments for tasks.
        
        Args:
            tasks: List of (task_gid, created_at, department, completed, assignee_gid) tuples
            users_by_department: Dict mapping department to list of user_gids
            
        Returns:
            List of Story objects
        """
        stories = []
        
        for task_gid, created_at, department, completed, assignee_gid in tasks:
            # Determine number of comments (power-law distribution)
            complexity = "complex" if random.random() < 0.1 else "normal" if random.random() < 0.5 else "simple"
            num_comments = generate_comment_count(complexity)
            
            if num_comments == 0:
                continue
            
            # Parse task creation time
            task_created = datetime.fromisoformat(
                created_at.replace("Z", "+00:00").replace(".000+00:00", "")
            )
            now = datetime.now()
            time_range = (now - task_created).days
            
            # Get users for this department
            dept_users = users_by_department.get(department, users_by_department.get("Operations", []))
            
            # Generate comments
            for i in range(num_comments):
                # Comment timestamp - spread over task lifetime
                if time_range > 0:
                    comment_offset = random.randint(0, time_range)
                else:
                    comment_offset = 0
                
                comment_created = (task_created + timedelta(days=comment_offset)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
                
                # Select commenter
                if dept_users:
                    # Mix of assignee and other team members
                    if assignee_gid and random.random() < 0.4:
                        commenter = assignee_gid
                    else:
                        commenter = random.choice(dept_users)
                else:
                    commenter = assignee_gid
                
                # Generate comment text
                comment_text = self._generate_comment_text(department, i, num_comments, completed)
                
                story = Story(
                    gid=self.generate_gid(),
                    resource_subtype=StoryResourceSubtype.COMMENT_ADDED,
                    text=comment_text,
                    html_text=f"<body>{comment_text}</body>",
                    is_pinned=random.random() < 0.02,  # 2% pinned
                    is_edited=random.random() < 0.05,  # 5% edited
                    target_gid=task_gid,
                    created_by_gid=commenter,
                    created_at=comment_created
                )
                stories.append(story)
            
            # Add system stories (assignment, completion, etc.)
            system_stories = self._generate_system_stories(
                task_gid=task_gid,
                task_created=task_created,
                completed=completed,
                assignee_gid=assignee_gid
            )
            stories.extend(system_stories)
        
        # Insert all stories
        records = [
            (
                s.gid, 
                s.resource_subtype.value if hasattr(s.resource_subtype, 'value') else s.resource_subtype,
                s.text, s.html_text, s.is_pinned, s.is_edited,
                s.target_gid, s.created_by_gid, s.created_at
            )
            for s in stories
        ]
        self.insert_batch(
            table="stories",
            columns=["gid", "resource_subtype", "text", "html_text", "is_pinned",
                    "is_edited", "target_gid", "created_by_gid", "created_at"],
            records=records
        )
        
        self.generated_count = len(stories)
        return stories
    
    def _generate_comment_text(
        self,
        department: str,
        index: int,
        total: int,
        completed: bool
    ) -> str:
        """Generate realistic comment text."""
        # Map department to template category
        dept_map = {
            "Engineering": "engineering",
            "Product": "product",
            "Marketing": "marketing",
            "Customer Success": "customer",
            "Sales": "general",
            "Operations": "general",
        }
        
        category = dept_map.get(department, "general")
        templates = COMMENT_TEMPLATES.get(category, []) + COMMENT_TEMPLATES["general"]
        
        # Select template based on position in conversation
        if index == 0:
            # First comment often sets context
            first_templates = [
                "Starting work on this.",
                "Taking this task.",
                "Investigating now.",
                "Looking into this.",
                "Got it - will prioritize.",
            ]
            return random.choice(first_templates + templates[:5])
        elif index == total - 1 and completed:
            # Last comment on completed task
            closing_templates = [
                "Done! ✅",
                "Completed and verified.",
                "All wrapped up.",
                "Finished - closing this out.",
                "Complete! Ready for review.",
            ]
            return random.choice(closing_templates)
        else:
            return random.choice(templates)
    
    def _generate_system_stories(
        self,
        task_gid: str,
        task_created: datetime,
        completed: bool,
        assignee_gid: str
    ) -> List[Story]:
        """Generate system activity stories."""
        stories = []
        now = datetime.now()
        
        # Assignment story
        if assignee_gid and random.random() < 0.7:
            assign_time = task_created + timedelta(minutes=random.randint(1, 60))
            if assign_time < now:
                stories.append(Story(
                    gid=self.generate_gid(),
                    resource_subtype=StoryResourceSubtype.ASSIGNED,
                    text=None,
                    html_text=None,
                    is_pinned=False,
                    is_edited=False,
                    target_gid=task_gid,
                    created_by_gid=assignee_gid,
                    created_at=assign_time.strftime("%Y-%m-%dT%H:%M:%S.000Z")
                ))
        
        # Completion story
        if completed:
            time_range = (now - task_created).days
            complete_time = task_created + timedelta(days=random.randint(1, max(1, time_range)))
            if complete_time > now:
                complete_time = now - timedelta(hours=random.randint(1, 24))
            
            stories.append(Story(
                gid=self.generate_gid(),
                resource_subtype=StoryResourceSubtype.MARKED_COMPLETE,
                text=None,
                html_text=None,
                is_pinned=False,
                is_edited=False,
                target_gid=task_gid,
                created_by_gid=assignee_gid,
                created_at=complete_time.strftime("%Y-%m-%dT%H:%M:%S.000Z")
            ))
        
        return stories

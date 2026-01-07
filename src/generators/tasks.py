"""
Task generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional

from .base import BaseGenerator
from ..models import Task, TaskProject, TaskResourceSubtype
from ..scrapers import get_project_templates
from ..utils import (
    generate_timestamp, generate_due_date, generate_completion_date,
    generate_task_count, should_be_completed, should_have_due_date
)
from ..utils.llm import LLMClient


class TaskGenerator(BaseGenerator):
    """Generates tasks for projects."""
    
    def __init__(self, settings, db_connection, llm_client: Optional[LLMClient] = None):
        super().__init__(settings, db_connection)
        self.llm_client = llm_client
        self.template_scraper = get_project_templates(self.settings.cache_dir)
    
    def generate(
        self,
        project_sections: Dict[str, List[Tuple[str, str]]],  # project_gid -> [(section_gid, section_name)]
        project_info: Dict[str, Dict],  # project_gid -> {team_gid, created_at, name, ...}
        team_users: Dict[str, List[str]],  # team_gid -> [user_gids]
        **kwargs
    ) -> Tuple[List[Task], List[TaskProject]]:
        """
        Generate tasks for projects.
        
        Args:
            project_sections: Dict mapping project_gid to list of (section_gid, section_name)
            project_info: Dict with project metadata
            team_users: Dict mapping team_gid to list of user_gids
            
        Returns:
            Tuple of (tasks list, task_projects list)
        """
        all_tasks = []
        all_task_projects = []
        
        for project_gid, sections in project_sections.items():
            info = project_info.get(project_gid, {})
            team_gid = info.get("team_gid")
            project_created = info.get("created_at", generate_timestamp())
            project_name = info.get("name", "Project")
            department = info.get("department", "operations")
            
            # Get users for this project's team
            users = team_users.get(team_gid, [])
            
            # Parse project creation datetime
            created_datetime = datetime.fromisoformat(
                project_created.replace("Z", "+00:00").replace(".000+00:00", "")
            )
            
            # Determine project type and task count
            project_type = self._infer_project_type(project_name)
            num_tasks = generate_task_count(project_type)
            num_tasks = min(num_tasks, self.settings.tasks_per_project_max)
            num_tasks = max(num_tasks, self.settings.tasks_per_project_min)
            
            # Track workload for assignment balancing
            workload = {user: 0 for user in users}
            
            # Generate tasks
            tasks, task_projects = self._generate_project_tasks(
                project_gid=project_gid,
                sections=sections,
                project_type=project_type,
                department=department,
                users=users,
                workload=workload,
                created_datetime=created_datetime,
                num_tasks=num_tasks
            )
            
            all_tasks.extend(tasks)
            all_task_projects.extend(task_projects)
        
        # Insert tasks
        task_records = [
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
            for t in all_tasks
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
            records=task_records
        )
        
        # Insert task-project associations
        tp_records = [
            (tp.task_gid, tp.project_gid, tp.section_gid, tp.position)
            for tp in all_task_projects
        ]
        self.insert_batch(
            table="task_projects",
            columns=["task_gid", "project_gid", "section_gid", "position"],
            records=tp_records
        )
        
        self.generated_count = len(all_tasks)
        return all_tasks, all_task_projects
    
    def _generate_project_tasks(
        self,
        project_gid: str,
        sections: List[Tuple[str, str]],
        project_type: str,
        department: str,
        users: List[str],
        workload: Dict[str, int],
        created_datetime: datetime,
        num_tasks: int
    ) -> Tuple[List[Task], List[TaskProject]]:
        """Generate tasks for a single project."""
        tasks = []
        task_projects = []
        
        # Section distribution weights
        # Earlier sections typically have fewer tasks (completed/done)
        # Later sections have more (backlog, in progress)
        section_count = len(sections)
        section_weights = self._get_section_weights(section_count, project_type)
        
        # Distribute tasks across sections
        section_task_counts = {}
        for i, (section_gid, section_name) in enumerate(sections):
            weight = section_weights[i] if i < len(section_weights) else 0.1
            section_task_counts[section_gid] = int(num_tasks * weight)
        
        # Ensure we hit num_tasks
        current_total = sum(section_task_counts.values())
        if current_total < num_tasks:
            diff = num_tasks - current_total
            # Add to middle sections
            middle_sections = list(section_task_counts.keys())[1:-1] if len(sections) > 2 else list(section_task_counts.keys())
            for i, section_gid in enumerate(middle_sections):
                if i < diff:
                    section_task_counts[section_gid] += 1
        
        position_in_section = {section_gid: 0 for section_gid, _ in sections}
        
        for section_gid, section_name in sections:
            count = section_task_counts.get(section_gid, 0)
            
            # Determine completion rate based on section
            is_done_section = any(word in section_name.lower() for word in ["done", "complete", "resolved", "published", "hired", "live"])
            is_backlog_section = any(word in section_name.lower() for word in ["backlog", "todo", "to do", "planning", "triage"])
            
            for _ in range(count):
                task, task_project = self._generate_single_task(
                    project_gid=project_gid,
                    section_gid=section_gid,
                    section_name=section_name,
                    project_type=project_type,
                    department=department,
                    users=users,
                    workload=workload,
                    created_datetime=created_datetime,
                    position=position_in_section[section_gid],
                    is_done_section=is_done_section,
                    is_backlog_section=is_backlog_section
                )
                
                tasks.append(task)
                task_projects.append(task_project)
                position_in_section[section_gid] += 1
                
                # Update workload
                if task.assignee_gid:
                    workload[task.assignee_gid] = workload.get(task.assignee_gid, 0) + 1
        
        return tasks, task_projects
    
    def _generate_single_task(
        self,
        project_gid: str,
        section_gid: str,
        section_name: str,
        project_type: str,
        department: str,
        users: List[str],
        workload: Dict[str, int],
        created_datetime: datetime,
        position: int,
        is_done_section: bool,
        is_backlog_section: bool
    ) -> Tuple[Task, TaskProject]:
        """Generate a single task."""
        
        # Task creation time - spread across history period
        task_created = generate_timestamp(
            base_date=created_datetime,
            days_offset_min=0,
            days_offset_max=self.settings.history_months * 30
        )
        task_created_dt = datetime.fromisoformat(
            task_created.replace("Z", "+00:00").replace(".000+00:00", "")
        )
        
        # Ensure task isn't created in the future
        now = datetime.now()
        if task_created_dt > now:
            task_created_dt = now - timedelta(hours=random.randint(1, 168))
            task_created = task_created_dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        
        # Generate task name
        task_name = self.template_scraper.get_task_template(department)
        
        # Generate description (20% empty, 50% short, 30% detailed)
        description = self._generate_description()
        
        # Due date
        has_due = should_have_due_date(project_type)
        due_on = None
        if has_due:
            due_on = generate_due_date(
                created_at=task_created_dt,
                distribution=self._map_project_type_to_distribution(project_type),
                avoid_weekends=random.random() < 0.85
            )
        
        # Completion status
        task_age_days = (now - task_created_dt).days
        is_past_due = due_on and datetime.strptime(due_on, "%Y-%m-%d") < now
        
        if is_done_section:
            completed = True
        elif is_backlog_section:
            completed = random.random() < 0.1  # 10% of backlog items done
        else:
            completed = should_be_completed(project_type, task_age_days, has_due, is_past_due)
        
        # Completion timestamp
        completed_at = None
        completed_by_gid = None
        if completed:
            completed_at = generate_completion_date(task_created_dt, due_on, is_past_due and random.random() < 0.3)
            
        # Assignee
        assignee_gid = None
        if users and random.random() > self.settings.unassigned_task_rate:
            # Weight assignment by inverse workload
            if workload:
                min_load = min(workload.values()) if workload.values() else 0
                weights = [max(1, 10 - (workload.get(u, 0) - min_load)) for u in users]
                assignee_gid = random.choices(users, weights=weights)[0]
            else:
                assignee_gid = random.choice(users)
            
            if completed:
                completed_by_gid = assignee_gid
        
        # Creator
        created_by_gid = random.choice(users) if users else None
        
        # Modified timestamp
        modified_at = task_created
        if completed and completed_at:
            modified_at = completed_at
        elif random.random() < 0.5:
            # Some tasks were modified after creation
            mod_dt = task_created_dt + timedelta(days=random.randint(0, task_age_days) if task_age_days > 0 else 0)
            if mod_dt <= now:
                modified_at = mod_dt.strftime("%Y-%m-%dT%H:%M:%S.000Z")
        
        # Resource subtype (mostly default tasks, some milestones)
        resource_subtype = TaskResourceSubtype.DEFAULT_TASK
        if random.random() < 0.05:
            resource_subtype = TaskResourceSubtype.MILESTONE
        
        task = Task(
            gid=self.generate_gid(),
            name=task_name,
            notes=description,
            html_notes=f"<body>{description}</body>" if description else None,
            resource_subtype=resource_subtype,
            completed=completed,
            completed_at=completed_at,
            completed_by_gid=completed_by_gid,
            due_on=due_on,
            due_at=None,
            start_on=None,
            start_at=None,
            assignee_gid=assignee_gid,
            assignee_section_gid=None,
            created_by_gid=created_by_gid,
            parent_gid=None,  # Top-level task
            num_subtasks=0,  # Will be updated by subtask generator
            num_likes=random.randint(0, 3) if random.random() < 0.2 else 0,
            is_rendered_as_separator=False,
            liked=False,
            permalink_url=None,
            created_at=task_created,
            modified_at=modified_at
        )
        
        task_project = TaskProject(
            task_gid=task.gid,
            project_gid=project_gid,
            section_gid=section_gid,
            position=position
        )
        
        return task, task_project
    
    def _generate_description(self) -> str:
        """Generate task description with realistic distribution."""
        rand = random.random()
        
        if rand < 0.20:
            # Empty description
            return ""
        elif rand < 0.70:
            # Short description (1-3 sentences)
            templates = [
                "See linked document for details.",
                "Follow up from team discussion.",
                "Requested by product team.",
                "Part of the Q{} initiative.".format(random.randint(1, 4)),
                "Blocked by dependency - waiting for upstream changes.",
                "Customer escalation - high priority.",
                "Technical debt item from last sprint.",
                "Needs design review before implementation.",
                "Documentation update required.",
                "Testing required before merge.",
            ]
            return random.choice(templates)
        else:
            # Detailed description with bullet points
            templates = [
                """## Requirements
- Implement the core functionality
- Add unit tests with >80% coverage
- Update documentation
- Get code review approval

## Acceptance Criteria
- Feature works as specified in PRD
- No regressions in existing tests
- Performance benchmarks pass""",
                """### Background
This task addresses feedback from customer interviews conducted last week.

### Tasks
1. Review existing implementation
2. Identify improvement areas
3. Implement changes
4. Test thoroughly
5. Deploy to staging""",
                """**Context**: Part of the {} initiative

**Steps**:
- [ ] Initial research
- [ ] Draft proposal
- [ ] Review with stakeholders
- [ ] Finalize and implement""".format(random.choice(["Q1", "Q2", "Q3", "Q4"])),
            ]
            return random.choice(templates)
    
    def _get_section_weights(self, section_count: int, project_type: str) -> List[float]:
        """Get task distribution weights for sections."""
        if section_count <= 1:
            return [1.0]
        
        # Different distributions for different project types
        if project_type == "sprint":
            # More tasks in "Done" for sprints
            weights = [0.1, 0.15, 0.25, 0.2, 0.15, 0.15]
        elif project_type == "bug_tracking":
            # More in "To Fix" and "Done"
            weights = [0.1, 0.3, 0.2, 0.15, 0.25]
        else:
            # Standard kanban - most in middle
            weights = [0.15, 0.25, 0.3, 0.15, 0.15]
        
        # Adjust to section count
        if len(weights) < section_count:
            weights.extend([0.1] * (section_count - len(weights)))
        elif len(weights) > section_count:
            weights = weights[:section_count]
        
        # Normalize
        total = sum(weights)
        return [w / total for w in weights]
    
    def _map_project_type_to_distribution(self, project_type: str) -> str:
        """Map project type to due date distribution."""
        if project_type in ["sprint", "bug_tracking"]:
            return "sprint"
        elif project_type in ["product_launch", "marketing_campaign", "quarterly_planning"]:
            return "project"
        else:
            return "standard"
    
    def _infer_project_type(self, project_name: str) -> str:
        """Infer project type from name."""
        name_lower = project_name.lower()
        
        if "sprint" in name_lower:
            return "sprint"
        elif "bug" in name_lower:
            return "bug_tracking"
        elif "campaign" in name_lower:
            return "marketing_campaign"
        elif "launch" in name_lower:
            return "product_launch"
        elif "onboard" in name_lower:
            return "onboarding"
        elif "planning" in name_lower or "quarter" in name_lower:
            return "quarterly_planning"
        else:
            return "operations"

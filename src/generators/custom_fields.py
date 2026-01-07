"""
Custom field generator.
"""

import random
from datetime import datetime
from typing import List, Dict, Tuple, Optional

from .base import BaseGenerator
from ..models import (
    CustomField, CustomFieldEnumOption, 
    ProjectCustomFieldSetting, TaskCustomFieldValue,
    CustomFieldType, ASANA_COLORS
)
from ..scrapers import get_project_templates
from ..utils import generate_timestamp


class CustomFieldGenerator(BaseGenerator):
    """Generates custom fields, options, and values."""
    
    def generate(
        self,
        workspace_gid: str,
        projects: List[Tuple[str, str]],  # (project_gid, project_type)
        tasks: List[Tuple[str, str]],  # (task_gid, project_gid)
        **kwargs
    ) -> Tuple[List[CustomField], List[CustomFieldEnumOption], 
               List[ProjectCustomFieldSetting], List[TaskCustomFieldValue]]:
        """
        Generate custom fields and their values.
        
        Args:
            workspace_gid: Workspace GID
            projects: List of (project_gid, project_type) tuples
            tasks: List of (task_gid, project_gid) tuples
            
        Returns:
            Tuple of (custom_fields, enum_options, project_settings, task_values)
        """
        template_scraper = get_project_templates(self.settings.cache_dir)
        
        custom_fields = []
        enum_options = []
        project_settings = []
        task_values = []
        
        created_at = generate_timestamp(
            base_date=datetime.now(),
            days_offset_min=-365,
            days_offset_max=-30
        )
        
        # Create workspace-level custom fields
        field_templates = template_scraper.custom_fields
        
        field_gid_map = {}  # field_name -> gid
        option_gid_map = {}  # (field_gid, option_name) -> option_gid
        
        for field_key, field_def in field_templates.items():
            field = CustomField(
                gid=self.generate_gid(),
                name=field_def["name"],
                description=f"Custom field for tracking {field_def['name'].lower()}",
                resource_subtype=CustomFieldType(field_def["type"]),
                is_global_to_workspace=True,
                workspace_gid=workspace_gid,
                precision=2 if field_def["type"] == "number" else None,
                format="none",
                currency_code=None,
                created_at=created_at
            )
            custom_fields.append(field)
            field_gid_map[field_key] = field.gid
            
            # Create enum options
            if field_def["options"]:
                for position, (name, color) in enumerate(field_def["options"]):
                    option = CustomFieldEnumOption(
                        gid=self.generate_gid(),
                        custom_field_gid=field.gid,
                        name=name,
                        color=color,
                        enabled=True,
                        position=position
                    )
                    enum_options.append(option)
                    option_gid_map[(field.gid, name)] = option.gid
        
        # Map projects to their custom fields
        project_field_map = {}  # project_gid -> [field_gids]
        
        for project_gid, project_type in projects:
            # Get appropriate fields for this project type
            field_names = self._get_fields_for_project_type(project_type)
            field_gids = [field_gid_map[name] for name in field_names if name in field_gid_map]
            project_field_map[project_gid] = field_gids
            
            # Create project custom field settings
            for position, field_gid in enumerate(field_gids):
                setting = ProjectCustomFieldSetting(
                    gid=self.generate_gid(),
                    project_gid=project_gid,
                    custom_field_gid=field_gid,
                    is_important=position == 0,  # First field is "important"
                    position=position
                )
                project_settings.append(setting)
        
        # Generate task custom field values
        for task_gid, project_gid in tasks:
            field_gids = project_field_map.get(project_gid, [])
            
            for field_gid in field_gids:
                # Only set values for ~60% of tasks
                if random.random() > 0.6:
                    continue
                
                # Find field type
                field = next((f for f in custom_fields if f.gid == field_gid), None)
                if not field:
                    continue
                
                value = self._generate_field_value(
                    field=field,
                    option_gid_map=option_gid_map,
                    task_gid=task_gid  # Pass the actual task_gid
                )
                if value:
                    task_values.append(value)
        
        # Insert custom fields
        self.insert_batch(
            table="custom_fields",
            columns=["gid", "name", "description", "resource_subtype", 
                    "is_global_to_workspace", "workspace_gid", "precision",
                    "format", "currency_code", "created_at"],
            records=[
                (f.gid, f.name, f.description, 
                 f.resource_subtype.value if hasattr(f.resource_subtype, 'value') else f.resource_subtype,
                 f.is_global_to_workspace, f.workspace_gid, f.precision,
                 f.format, f.currency_code, f.created_at)
                for f in custom_fields
            ]
        )
        
        # Insert enum options
        self.insert_batch(
            table="custom_field_enum_options",
            columns=["gid", "custom_field_gid", "name", "color", "enabled", "position"],
            records=[
                (o.gid, o.custom_field_gid, o.name, o.color, o.enabled, o.position)
                for o in enum_options
            ]
        )
        
        # Insert project settings
        self.insert_batch(
            table="project_custom_field_settings",
            columns=["gid", "project_gid", "custom_field_gid", "is_important", "position"],
            records=[
                (s.gid, s.project_gid, s.custom_field_gid, s.is_important, s.position)
                for s in project_settings
            ]
        )
        
        # Insert task values
        self.insert_batch(
            table="task_custom_field_values",
            columns=["gid", "task_gid", "custom_field_gid", "text_value",
                    "number_value", "enum_value_gid", "date_value", "display_value"],
            records=[
                (v.gid, v.task_gid, v.custom_field_gid, v.text_value,
                 v.number_value, v.enum_value_gid, v.date_value, v.display_value)
                for v in task_values
            ]
        )
        
        self.generated_count = len(custom_fields)
        return custom_fields, enum_options, project_settings, task_values
    
    def _get_fields_for_project_type(self, project_type: str) -> List[str]:
        """Get appropriate custom fields for a project type."""
        type_fields = {
            "sprint": ["priority", "story_points", "sprint", "team"],
            "bug_tracking": ["priority", "status", "effort"],
            "marketing_campaign": ["priority", "status", "quarter"],
            "product_launch": ["priority", "status", "effort"],
            "operations": ["priority", "status"],
            "quarterly_planning": ["priority", "quarter", "status"],
            "onboarding": ["status", "effort"],
        }
        
        return type_fields.get(project_type, ["priority", "status"])
    
    def _generate_field_value(
        self,
        field: CustomField,
        option_gid_map: Dict[Tuple[str, str], str],
        task_gid: str
    ) -> Optional[TaskCustomFieldValue]:
        """Generate a value for a custom field."""
        
        value = TaskCustomFieldValue(
            gid=self.generate_gid(),
            task_gid=task_gid,
            custom_field_gid=field.gid,
            text_value=None,
            number_value=None,
            enum_value_gid=None,
            date_value=None,
            display_value=None
        )
        
        field_type = field.resource_subtype
        if hasattr(field_type, 'value'):
            field_type = field_type.value
        
        if field_type == "enum":
            # Pick a random option
            field_options = [(fid, opt_gid) for (fid, name), opt_gid in option_gid_map.items() 
                           if fid == field.gid]
            if field_options:
                _, option_gid = random.choice(field_options)
                value.enum_value_gid = option_gid
        elif field_type == "number":
            # Generate number value
            if "points" in field.name.lower():
                value.number_value = random.choice([1, 2, 3, 5, 8, 13])
            else:
                value.number_value = random.randint(1, 100)
            value.display_value = str(value.number_value)
        elif field_type == "text":
            value.text_value = f"Value for {field.name}"
            value.display_value = value.text_value
        elif field_type == "date":
            from ..utils import generate_date
            value.date_value = generate_date(days_offset_min=0, days_offset_max=30)
            value.display_value = value.date_value
        
        return value

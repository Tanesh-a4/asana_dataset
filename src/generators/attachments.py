"""
Attachment generator.
"""

import random
from datetime import datetime, timedelta
from typing import List, Tuple

from .base import BaseGenerator
from ..models import Attachment, AttachmentSubtype
from ..utils import generate_timestamp


# File templates by type
FILE_TEMPLATES = {
    "documents": [
        ("PRD - {}.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", 50000, 500000),
        ("Spec - {}.pdf", "application/pdf", 100000, 2000000),
        ("Requirements - {}.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", 30000, 300000),
        ("Notes - {}.txt", "text/plain", 1000, 50000),
        ("Meeting Notes - {}.md", "text/markdown", 2000, 30000),
    ],
    "spreadsheets": [
        ("Data - {}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 50000, 5000000),
        ("Analysis - {}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 100000, 10000000),
        ("Metrics - {}.csv", "text/csv", 10000, 1000000),
        ("Report - {}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 50000, 3000000),
    ],
    "presentations": [
        ("Deck - {}.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", 500000, 20000000),
        ("Slides - {}.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", 200000, 10000000),
        ("Proposal - {}.pdf", "application/pdf", 200000, 5000000),
    ],
    "images": [
        ("Screenshot - {}.png", "image/png", 50000, 2000000),
        ("Design - {}.png", "image/png", 100000, 5000000),
        ("Mockup - {}.png", "image/png", 200000, 10000000),
        ("Wireframe - {}.png", "image/png", 50000, 1000000),
        ("Logo - {}.svg", "image/svg+xml", 5000, 100000),
    ],
    "code": [
        ("config.json", "application/json", 500, 10000),
        ("schema.sql", "application/sql", 1000, 50000),
        ("data.json", "application/json", 5000, 500000),
        ("export.csv", "text/csv", 10000, 5000000),
    ],
}


class AttachmentGenerator(BaseGenerator):
    """Generates attachments for tasks."""
    
    def generate(
        self,
        tasks: List[Tuple[str, str, str]],  # (task_gid, created_at, department)
        **kwargs
    ) -> List[Attachment]:
        """
        Generate attachments for tasks.
        
        Args:
            tasks: List of (task_gid, created_at, department) tuples
            
        Returns:
            List of Attachment objects
        """
        attachments = []
        
        # Department preferences for file types
        dept_file_weights = {
            "Engineering": {"code": 0.3, "images": 0.2, "documents": 0.3, "spreadsheets": 0.2},
            "Product": {"documents": 0.4, "presentations": 0.2, "images": 0.3, "spreadsheets": 0.1},
            "Design": {"images": 0.6, "documents": 0.2, "presentations": 0.2},
            "Marketing": {"presentations": 0.3, "images": 0.4, "documents": 0.2, "spreadsheets": 0.1},
            "Sales": {"presentations": 0.4, "documents": 0.3, "spreadsheets": 0.3},
            "Operations": {"spreadsheets": 0.4, "documents": 0.4, "presentations": 0.2},
        }
        
        for task_gid, created_at, department in tasks:
            # Only ~15% of tasks have attachments
            if random.random() > 0.15:
                continue
            
            task_created = datetime.fromisoformat(
                created_at.replace("Z", "+00:00").replace(".000+00:00", "")
            )
            now = datetime.now()
            
            # Number of attachments (usually 1, sometimes more)
            num_attachments = random.choices([1, 2, 3], weights=[0.7, 0.2, 0.1])[0]
            
            # Get file type weights for department
            weights = dept_file_weights.get(department, {"documents": 0.5, "spreadsheets": 0.3, "images": 0.2})
            
            for _ in range(num_attachments):
                # Select file type
                file_type = random.choices(
                    list(weights.keys()),
                    weights=list(weights.values())
                )[0]
                
                # Select file template
                templates = FILE_TEMPLATES.get(file_type, FILE_TEMPLATES["documents"])
                template = random.choice(templates)
                
                name_template, mime_type, min_size, max_size = template
                
                # Generate filename
                suffix = random.randint(1, 999)
                filename = name_template.format(suffix)
                
                # Generate size
                size = random.randint(min_size, max_size)
                
                # Attachment created after task
                time_range = (now - task_created).days
                if time_range > 0:
                    offset = random.randint(0, min(time_range, 30))
                else:
                    offset = 0
                
                attachment_created = (task_created + timedelta(days=offset)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
                
                # Determine attachment source
                subtype = random.choices(
                    [AttachmentSubtype.ASANA, AttachmentSubtype.GDRIVE, AttachmentSubtype.DROPBOX],
                    weights=[0.6, 0.25, 0.15]
                )[0]
                
                host = None
                if subtype == AttachmentSubtype.GDRIVE:
                    host = "drive.google.com"
                elif subtype == AttachmentSubtype.DROPBOX:
                    host = "www.dropbox.com"
                
                attachment = Attachment(
                    gid=self.generate_gid(),
                    name=filename,
                    resource_subtype=subtype,
                    host=host,
                    parent_gid=task_gid,
                    download_url=None,  # Would be dynamic in real Asana
                    view_url=f"https://app.asana.com/0/attachment/{self.generate_gid()}",
                    permanent_url=None,
                    size=size,
                    created_at=attachment_created
                )
                attachments.append(attachment)
        
        # Insert attachments
        self.insert_batch(
            table="attachments",
            columns=["gid", "name", "resource_subtype", "host", "parent_gid",
                    "download_url", "view_url", "permanent_url", "size", "created_at"],
            records=[
                (a.gid, a.name, 
                 a.resource_subtype.value if hasattr(a.resource_subtype, 'value') else a.resource_subtype,
                 a.host, a.parent_gid, a.download_url, a.view_url, a.permanent_url,
                 a.size, a.created_at)
                for a in attachments
            ]
        )
        
        self.generated_count = len(attachments)
        return attachments

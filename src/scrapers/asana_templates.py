"""
Asana project template patterns.

Provides realistic section names, task templates, and project structures
based on common Asana usage patterns.
"""

import random
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


# Section templates by project type
SECTION_TEMPLATES = {
    "kanban": [
        "Backlog",
        "To Do",
        "In Progress",
        "In Review",
        "Done",
    ],
    "sprint": [
        "Sprint Backlog",
        "In Development",
        "Code Review",
        "QA",
        "Ready for Release",
        "Done",
    ],
    "marketing_campaign": [
        "Planning",
        "Content Creation",
        "Design",
        "Review & Approval",
        "Scheduled",
        "Published",
    ],
    "product_launch": [
        "Discovery",
        "Planning",
        "Development",
        "Testing",
        "Launch Prep",
        "Post-Launch",
    ],
    "bug_tracking": [
        "Triage",
        "To Fix",
        "In Progress",
        "Testing",
        "Resolved",
        "Won't Fix",
    ],
    "hiring": [
        "Job Posting",
        "Sourcing",
        "Phone Screen",
        "On-site",
        "Offer",
        "Hired",
    ],
    "onboarding": [
        "Pre-boarding",
        "Week 1",
        "Week 2",
        "Month 1",
        "Completed",
    ],
    "event": [
        "Planning",
        "Logistics",
        "Content",
        "Promotion",
        "Day-of",
        "Follow-up",
    ],
    "customer_project": [
        "Kickoff",
        "Discovery",
        "Implementation",
        "Testing",
        "Training",
        "Go-Live",
    ],
    "quarterly_planning": [
        "Goals",
        "Initiatives",
        "Key Results",
        "Dependencies",
        "Review",
    ],
}

# Task templates by department/project type
TASK_TEMPLATES = {
    "engineering": {
        "patterns": [
            "Implement {feature}",
            "Fix bug in {component}",
            "Refactor {component}",
            "Add unit tests for {component}",
            "Update documentation for {feature}",
            "Review PR for {feature}",
            "Investigate {issue}",
            "Optimize {component} performance",
            "Add logging to {component}",
            "Set up monitoring for {feature}",
            "Migrate {component} to new {technology}",
            "Create API endpoint for {feature}",
            "Implement error handling in {component}",
            "Add validation for {feature} inputs",
            "Deploy {feature} to staging",
            "Write integration tests for {component}",
            "Update dependencies in {component}",
            "Fix security vulnerability in {component}",
            "Add caching for {feature}",
            "Create database migration for {feature}",
        ],
        "components": [
            "authentication", "user service", "payment processing",
            "notification system", "search functionality", "dashboard",
            "API gateway", "data pipeline", "cache layer", "message queue",
            "admin panel", "reporting module", "analytics service",
            "file upload", "webhook handler", "rate limiter",
        ],
        "features": [
            "SSO integration", "two-factor auth", "password reset",
            "bulk import", "export functionality", "audit logging",
            "role-based access", "API versioning", "GraphQL support",
            "real-time updates", "batch processing", "scheduled jobs",
        ],
    },
    "product": {
        "patterns": [
            "Write PRD for {feature}",
            "Create wireframes for {feature}",
            "Conduct user interviews for {feature}",
            "Analyze metrics for {feature}",
            "Review competitor {feature}",
            "Define success metrics for {feature}",
            "Create user stories for {feature}",
            "Plan A/B test for {feature}",
            "Write release notes for {feature}",
            "Update product roadmap",
            "Prioritize backlog items",
            "Schedule feature demo",
            "Gather feedback on {feature}",
            "Create feature flag strategy",
            "Document edge cases for {feature}",
        ],
        "features": [
            "onboarding flow", "pricing page", "dashboard redesign",
            "mobile experience", "search improvements", "collaboration features",
            "notification preferences", "integrations marketplace", "billing portal",
        ],
    },
    "design": {
        "patterns": [
            "Create mockups for {feature}",
            "Design {component} component",
            "Update design system with {element}",
            "Create icons for {feature}",
            "Review designs with engineering",
            "Conduct usability testing for {feature}",
            "Create prototype for {feature}",
            "Update style guide",
            "Design email templates",
            "Create marketing assets for {campaign}",
            "Design landing page for {feature}",
            "Update brand guidelines",
        ],
        "components": [
            "button", "modal", "form", "navigation", "card",
            "table", "chart", "sidebar", "header", "footer",
        ],
        "elements": [
            "color palette", "typography", "spacing system",
            "icons", "illustrations", "animations",
        ],
    },
    "marketing": {
        "patterns": [
            "Write blog post about {topic}",
            "Create social media content for {campaign}",
            "Design email campaign for {campaign}",
            "Set up tracking for {campaign}",
            "Analyze {campaign} performance",
            "Update website copy for {page}",
            "Create case study for {customer}",
            "Plan webinar on {topic}",
            "Write press release for {announcement}",
            "Update SEO for {page}",
            "Create ad creative for {campaign}",
            "Set up nurture sequence for {segment}",
            "Review marketing metrics",
            "Schedule social posts",
            "Coordinate with PR agency",
        ],
        "topics": [
            "product updates", "industry trends", "best practices",
            "customer success", "team culture", "technical deep-dive",
        ],
        "campaigns": [
            "Q1 launch", "product hunt", "enterprise push",
            "webinar series", "holiday promotion", "brand awareness",
        ],
    },
    "sales": {
        "patterns": [
            "Prepare proposal for {customer}",
            "Follow up with {customer}",
            "Schedule demo for {customer}",
            "Update CRM for {customer}",
            "Negotiate contract with {customer}",
            "Send pricing to {customer}",
            "Conduct discovery call with {customer}",
            "Prepare QBR for {customer}",
            "Create custom demo for {customer}",
            "Review account plan for {customer}",
            "Coordinate with legal on {customer} contract",
            "Set up trial for {customer}",
            "Process renewal for {customer}",
        ],
        "customers": [
            "Acme Corp", "TechStart Inc", "Global Systems",
            "Innovation Labs", "Digital First", "CloudNine",
        ],
    },
    "operations": {
        "patterns": [
            "Review {process} process",
            "Update {document} documentation",
            "Schedule {meeting} meeting",
            "Prepare {report} report",
            "Audit {system} compliance",
            "Renew {vendor} contract",
            "Update {policy} policy",
            "Review budget for {department}",
            "Process {type} requests",
            "Coordinate {event}",
            "Set up {tool} access",
            "Create {process} checklist",
        ],
        "processes": [
            "onboarding", "offboarding", "expense", "procurement",
            "travel", "equipment", "time-off", "performance review",
        ],
        "documents": [
            "employee handbook", "security policy", "expense policy",
            "travel guidelines", "remote work policy", "code of conduct",
        ],
    },
    "customer_success": {
        "patterns": [
            "Onboard {customer}",
            "Conduct check-in with {customer}",
            "Prepare QBR for {customer}",
            "Address escalation from {customer}",
            "Train {customer} on new feature",
            "Review usage data for {customer}",
            "Create success plan for {customer}",
            "Follow up on NPS feedback from {customer}",
            "Coordinate implementation for {customer}",
            "Document use case for {customer}",
            "Schedule executive sponsor call for {customer}",
        ],
        "customers": [
            "Enterprise Co", "Growth Startup", "Tech Giant",
            "Regional Bank", "Healthcare System", "Retail Chain",
        ],
    },
}

# Custom field definitions
CUSTOM_FIELD_TEMPLATES = {
    "priority": {
        "name": "Priority",
        "type": "enum",
        "options": [
            ("P0 - Critical", "red"),
            ("P1 - High", "orange"),
            ("P2 - Medium", "yellow"),
            ("P3 - Low", "blue"),
        ],
    },
    "status": {
        "name": "Status",
        "type": "enum",
        "options": [
            ("Not Started", "light-warm-gray"),
            ("On Track", "green"),
            ("At Risk", "yellow"),
            ("Blocked", "red"),
            ("Complete", "blue"),
        ],
    },
    "effort": {
        "name": "Effort",
        "type": "enum",
        "options": [
            ("XS", "light-blue"),
            ("S", "blue"),
            ("M", "purple"),
            ("L", "orange"),
            ("XL", "red"),
        ],
    },
    "story_points": {
        "name": "Story Points",
        "type": "number",
        "options": None,
    },
    "sprint": {
        "name": "Sprint",
        "type": "enum",
        "options": [
            ("Sprint 1", None),
            ("Sprint 2", None),
            ("Sprint 3", None),
            ("Sprint 4", None),
            ("Backlog", None),
        ],
    },
    "team": {
        "name": "Team",
        "type": "enum",
        "options": [
            ("Frontend", "blue"),
            ("Backend", "green"),
            ("Mobile", "purple"),
            ("DevOps", "orange"),
            ("QA", "yellow"),
        ],
    },
    "customer": {
        "name": "Customer",
        "type": "text",
        "options": None,
    },
    "revenue_impact": {
        "name": "Revenue Impact",
        "type": "enum",
        "options": [
            ("High", "green"),
            ("Medium", "yellow"),
            ("Low", "light-warm-gray"),
        ],
    },
    "quarter": {
        "name": "Quarter",
        "type": "enum",
        "options": [
            ("Q1", None),
            ("Q2", None),
            ("Q3", None),
            ("Q4", None),
        ],
    },
    "due_date_type": {
        "name": "Due Date Type",
        "type": "enum",
        "options": [
            ("Hard Deadline", "red"),
            ("Soft Deadline", "yellow"),
            ("Flexible", "blue"),
        ],
    },
}

# Tag templates
TAG_TEMPLATES = [
    ("bug", "red"),
    ("feature", "blue"),
    ("improvement", "green"),
    ("documentation", "purple"),
    ("urgent", "red"),
    ("blocked", "orange"),
    ("needs-review", "yellow"),
    ("customer-facing", "teal"),
    ("internal", "light-warm-gray"),
    ("technical-debt", "dark-orange"),
    ("security", "dark-red"),
    ("performance", "dark-blue"),
    ("design", "pink"),
    ("mobile", "purple"),
    ("api", "blue"),
    ("database", "green"),
    ("infrastructure", "orange"),
    ("testing", "yellow"),
    ("launch", "teal"),
    ("experiment", "light-purple"),
]


class AsanaTemplateScraper:
    """
    Provides Asana project templates and patterns.
    """
    
    def __init__(self, cache_dir: Optional[Path] = None):
        self.cache_dir = cache_dir
        self.section_templates = SECTION_TEMPLATES
        self.task_templates = TASK_TEMPLATES
        self.custom_fields = CUSTOM_FIELD_TEMPLATES
        self.tags = TAG_TEMPLATES
    
    def get_sections(self, project_type: str = "kanban") -> List[str]:
        """
        Get section names for a project type.
        
        Args:
            project_type: Type of project
            
        Returns:
            List of section names in order
        """
        # Normalize project type
        normalized = project_type.lower().replace(" ", "_").replace("-", "_")
        
        # Find matching template
        sections = self.section_templates.get(normalized)
        if not sections:
            # Try partial match
            for key, value in self.section_templates.items():
                if key in normalized or normalized in key:
                    sections = value
                    break
        
        if not sections:
            sections = self.section_templates["kanban"]
        
        return sections
    
    def get_task_template(
        self,
        department: str,
        fill_placeholders: bool = True
    ) -> str:
        """
        Get a task name template for a department.
        
        Args:
            department: Department name
            fill_placeholders: Whether to fill in placeholder values
            
        Returns:
            Task name string
        """
        # Normalize department
        normalized = department.lower().replace(" ", "_")
        
        # Find matching templates
        templates = self.task_templates.get(normalized)
        if not templates:
            for key, value in self.task_templates.items():
                if key in normalized or normalized in key:
                    templates = value
                    break
        
        if not templates:
            templates = self.task_templates["operations"]
        
        # Select pattern
        pattern = random.choice(templates["patterns"])
        
        if fill_placeholders:
            # Fill in placeholders
            for placeholder in ["{feature}", "{component}", "{system}"]:
                if placeholder in pattern:
                    replacement = random.choice(
                        templates.get("components", templates.get("features", ["item"]))
                    )
                    pattern = pattern.replace(placeholder, replacement)
            
            for placeholder, key in [
                ("{topic}", "topics"),
                ("{campaign}", "campaigns"),
                ("{customer}", "customers"),
                ("{page}", "topics"),
                ("{process}", "processes"),
                ("{document}", "documents"),
                ("{element}", "elements"),
                ("{issue}", "features"),
                ("{technology}", "features"),
                ("{announcement}", "topics"),
                ("{segment}", "topics"),
                ("{vendor}", "customers"),
                ("{policy}", "documents"),
                ("{department}", "topics"),
                ("{type}", "processes"),
                ("{event}", "topics"),
                ("{tool}", "features"),
                ("{meeting}", "processes"),
                ("{report}", "documents"),
            ]:
                if placeholder in pattern:
                    options = templates.get(key, ["item"])
                    pattern = pattern.replace(placeholder, random.choice(options))
        
        return pattern
    
    def get_custom_field_templates(
        self,
        project_type: str = "default"
    ) -> List[Dict]:
        """
        Get custom field templates appropriate for a project type.
        
        Args:
            project_type: Type of project
            
        Returns:
            List of custom field definitions
        """
        # Different project types use different custom fields
        field_sets = {
            "sprint": ["priority", "story_points", "sprint", "team"],
            "bug_tracking": ["priority", "status", "effort", "team"],
            "marketing": ["priority", "status", "quarter", "revenue_impact"],
            "sales": ["priority", "status", "customer", "revenue_impact"],
            "default": ["priority", "status", "effort"],
        }
        
        # Normalize
        normalized = project_type.lower().replace(" ", "_").replace("-", "_")
        
        # Find matching set
        field_names = field_sets.get(normalized)
        if not field_names:
            for key, value in field_sets.items():
                if key in normalized or normalized in key:
                    field_names = value
                    break
        
        if not field_names:
            field_names = field_sets["default"]
        
        # Return full definitions
        return [self.custom_fields[name] for name in field_names if name in self.custom_fields]
    
    def get_tags(self, count: int = 10) -> List[Tuple[str, Optional[str]]]:
        """
        Get tag templates.
        
        Args:
            count: Number of tags to return
            
        Returns:
            List of (name, color) tuples
        """
        if count >= len(self.tags):
            return self.tags
        return random.sample(self.tags, count)


# Singleton instance
_template_scraper: Optional[AsanaTemplateScraper] = None


def get_project_templates(cache_dir: Optional[Path] = None) -> AsanaTemplateScraper:
    """Get or create the template scraper singleton."""
    global _template_scraper
    if _template_scraper is None:
        _template_scraper = AsanaTemplateScraper(cache_dir)
    return _template_scraper

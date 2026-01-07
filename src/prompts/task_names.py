"""
LLM prompts for generating realistic task names.
"""

from typing import List, Dict, Any


TASK_NAME_SYSTEM_PROMPT = """You are an expert at generating realistic task names for a B2B SaaS company's project management system (Asana).

The company is a mid-to-large B2B SaaS business (5,000-10,000 employees) with departments including:
- Engineering (backend, frontend, mobile, infrastructure, QA)
- Product (product management, design, user research)
- Marketing (content, growth, brand, events)
- Sales (enterprise, mid-market, SDR)
- Customer Success (support, implementation, CSM)
- Operations (HR, legal, finance, IT)

Generate task names that:
1. Are concise but descriptive (4-10 words typically)
2. Use realistic business terminology
3. Follow common naming patterns:
   - Action verbs: "Implement", "Review", "Create", "Update", "Fix", "Analyze"
   - Include specific features, components, or objectives
   - Reference real-world concerns like performance, security, UX
4. Match the department and project context
5. Vary in specificity (some high-level, some detailed)

Do NOT:
- Use placeholder text like "Task 1" or "TODO"
- Generate identical or near-identical names
- Include dates or sprint numbers in names
- Use overly generic names like "Work on feature"
"""


TASK_NAME_USER_PROMPT_TEMPLATE = """Generate {count} unique task names for:
- Department: {department}
- Project Type: {project_type}
- Section: {section}

Context: {context}

Return ONLY the task names, one per line, no numbering or extra text."""


def generate_task_name_prompt(
    count: int,
    department: str,
    project_type: str,
    section: str,
    context: str = ""
) -> Dict[str, str]:
    """
    Generate a prompt for task name generation.
    
    Args:
        count: Number of task names to generate.
        department: Department name (Engineering, Product, etc.)
        project_type: Type of project (sprint, bug_tracking, etc.)
        section: Section name the tasks belong to.
        context: Additional context about the project.
        
    Returns:
        Dict with 'system' and 'user' prompt strings.
    """
    context_str = context if context else f"A {project_type} project in the {department} department."
    
    user_prompt = TASK_NAME_USER_PROMPT_TEMPLATE.format(
        count=count,
        department=department,
        project_type=project_type,
        section=section,
        context=context_str
    )
    
    return {
        "system": TASK_NAME_SYSTEM_PROMPT,
        "user": user_prompt
    }


# Fallback templates when LLM is unavailable
FALLBACK_TASK_NAMES = {
    "Engineering": {
        "To Do": [
            "Implement user authentication flow",
            "Set up CI/CD pipeline",
            "Create database migration script",
            "Design API schema for {feature}",
            "Review security audit findings",
            "Update dependencies to latest versions",
            "Configure monitoring alerts",
            "Write unit tests for {component}",
        ],
        "In Progress": [
            "Refactor legacy codebase",
            "Debug performance issue in {component}",
            "Integrate third-party API",
            "Optimize database queries",
            "Implement caching layer",
        ],
        "Done": [
            "Deploy feature to staging",
            "Complete code review",
            "Fix production bug #{number}",
            "Update API documentation",
        ],
        "Backlog": [
            "Research new framework options",
            "Technical debt cleanup",
            "Improve test coverage",
            "Investigate alternative solutions",
        ]
    },
    "Product": {
        "To Do": [
            "Write PRD for {feature}",
            "Conduct user research interviews",
            "Create wireframes for {screen}",
            "Define success metrics",
            "Prioritize Q{quarter} roadmap",
        ],
        "In Progress": [
            "Finalize design specs",
            "Review competitive analysis",
            "Iterate on prototype feedback",
        ],
        "Done": [
            "Complete stakeholder review",
            "Sign off on requirements",
        ],
        "Backlog": [
            "Explore new market opportunity",
            "Analyze user feedback trends",
        ]
    },
    "Marketing": {
        "To Do": [
            "Create campaign landing page",
            "Write blog post on {topic}",
            "Design email templates",
            "Plan webinar content",
            "Review ad copy",
        ],
        "In Progress": [
            "Edit video content",
            "A/B test email subject lines",
            "Update website copy",
        ],
        "Done": [
            "Publish case study",
            "Launch social campaign",
        ],
        "Backlog": [
            "Brainstorm Q{quarter} campaigns",
            "Research influencer partnerships",
        ]
    },
    "Sales": {
        "To Do": [
            "Prepare demo for {company}",
            "Update sales deck",
            "Follow up on leads from {event}",
            "Create proposal for {deal}",
        ],
        "In Progress": [
            "Negotiate enterprise contract",
            "Schedule discovery call",
        ],
        "Done": [
            "Close deal with {company}",
            "Send contract to legal",
        ],
        "Backlog": [
            "Research target accounts",
            "Build territory plan",
        ]
    },
    "Customer Success": {
        "To Do": [
            "Onboard new customer {company}",
            "Schedule QBR meeting",
            "Create training materials",
            "Review support tickets",
        ],
        "In Progress": [
            "Resolve escalated issue",
            "Conduct health check",
        ],
        "Done": [
            "Complete implementation",
            "Deliver training session",
        ],
        "Backlog": [
            "Build customer playbook",
            "Analyze churn patterns",
        ]
    },
    "Operations": {
        "To Do": [
            "Update employee handbook",
            "Review vendor contracts",
            "Process expense reports",
            "Schedule team all-hands",
        ],
        "In Progress": [
            "Conduct compliance audit",
            "Implement new HRIS system",
        ],
        "Done": [
            "Complete budget review",
            "Finalize office lease",
        ],
        "Backlog": [
            "Research benefit providers",
            "Plan office expansion",
        ]
    }
}


def get_fallback_task_names(
    department: str,
    section: str,
    count: int = 10
) -> List[str]:
    """
    Get fallback task names when LLM is unavailable.
    
    Args:
        department: Department name.
        section: Section name.
        count: Number of names to return.
        
    Returns:
        List of task names.
    """
    import random
    
    dept_templates = FALLBACK_TASK_NAMES.get(department, FALLBACK_TASK_NAMES["Operations"])
    
    # Map section to category
    section_lower = section.lower()
    if "done" in section_lower or "complete" in section_lower:
        category = "Done"
    elif "progress" in section_lower or "doing" in section_lower:
        category = "In Progress"
    elif "backlog" in section_lower or "later" in section_lower:
        category = "Backlog"
    else:
        category = "To Do"
    
    templates = dept_templates.get(category, dept_templates.get("To Do", []))
    
    # Generate names from templates
    names = []
    fillers = {
        "feature": ["dashboard", "notifications", "search", "analytics", "settings"],
        "component": ["auth module", "API gateway", "cache layer", "message queue"],
        "screen": ["home page", "user profile", "settings panel", "dashboard"],
        "topic": ["industry trends", "best practices", "customer success"],
        "company": ["Acme Corp", "TechStart Inc", "Global Solutions"],
        "event": ["webinar", "conference", "product launch"],
        "deal": ["Q4 enterprise deal", "annual renewal", "expansion"],
        "quarter": ["1", "2", "3", "4"],
        "number": [str(i) for i in range(1000, 2000)]
    }
    
    for _ in range(count):
        template = random.choice(templates)
        name = template
        
        for key, values in fillers.items():
            if "{" + key + "}" in name:
                name = name.replace("{" + key + "}", random.choice(values))
        
        names.append(name)
    
    return names

"""
LLM prompts for generating realistic comments.
"""

from typing import Dict, List


COMMENT_SYSTEM_PROMPT = """You are an expert at generating realistic task comments for a B2B SaaS company's project management system (Asana).

The company is a mid-to-large B2B SaaS business (5,000-10,000 employees).

Generate comments that:
1. Sound natural and conversational
2. Vary in length from brief (1 line) to detailed (multiple paragraphs)
3. Match workplace communication patterns:
   - Status updates
   - Questions and clarifications
   - Technical discussions (for engineering)
   - Feedback and reviews
   - Blockers and escalations
   - Celebrations and acknowledgments
4. Use appropriate tone for business context
5. Include realistic elements:
   - @mentions (represented as @name)
   - References to other tasks, PRs, tickets
   - Links and attachments (as placeholders)
   - Emoji reactions (sparingly)
   - Technical terms for relevant departments

Do NOT:
- Be overly formal or robotic
- Generate offensive or inappropriate content
- Use excessive emojis
- Include real personal information
"""


COMMENT_USER_PROMPT_TEMPLATE = """Generate {count} unique comments for a task:
- Task Name: {task_name}
- Department: {department}
- Comment Position: {position} (e.g., "first comment", "middle of thread", "closing comment")
- Task Status: {task_status}

Context: {context}

Return ONLY the comments, separated by "---" on its own line."""


def generate_comment_prompt(
    count: int,
    task_name: str,
    department: str,
    position: str = "middle",
    task_status: str = "in progress",
    context: str = ""
) -> Dict[str, str]:
    """
    Generate a prompt for comment generation.
    
    Args:
        count: Number of comments to generate.
        task_name: The task name.
        department: Department name.
        position: Position in conversation (first, middle, closing)
        task_status: Current task status.
        context: Additional context.
        
    Returns:
        Dict with 'system' and 'user' prompt strings.
    """
    context_str = context if context else f"A task in the {department} department."
    
    user_prompt = COMMENT_USER_PROMPT_TEMPLATE.format(
        count=count,
        task_name=task_name,
        department=department,
        position=position,
        task_status=task_status,
        context=context_str
    )
    
    return {
        "system": COMMENT_SYSTEM_PROMPT,
        "user": user_prompt
    }


# Fallback comment templates when LLM is unavailable
FALLBACK_COMMENT_TEMPLATES = {
    "first": {
        "Engineering": [
            "Taking this on. Will start with the investigation.",
            "I'll look into this today.",
            "Assigned to me - will provide an update by EOD.",
            "Starting work on this. Going to review the existing code first.",
            "On it. Let me scope out the changes needed.",
        ],
        "Product": [
            "Thanks for creating this. I'll review and add more details.",
            "Starting the research phase for this.",
            "Will gather requirements and update the task.",
        ],
        "Marketing": [
            "Great idea! I'll draft something this week.",
            "Starting on this. Will share the first draft soon.",
            "Taking this on - will sync with the team on approach.",
        ],
        "Sales": [
            "Following up on this today.",
            "Will reach out to the customer this afternoon.",
            "On my radar - scheduling the call now.",
        ],
        "Customer Success": [
            "Reaching out to the customer now.",
            "I'll handle this - will update once I hear back.",
            "Taking ownership. Will provide status update soon.",
        ],
        "Operations": [
            "Processing this request.",
            "I'll take care of this today.",
            "Working on it - should be done by EOD.",
        ],
    },
    "middle": {
        "Engineering": [
            "Made some progress. Found the root cause - it's in the auth module.",
            "PR is up for review: #1234",
            "Blocked on API changes. @alex can you review?",
            "Tests are passing now. Moving to staging.",
            "Hit a snag with the database migration. Looking into alternatives.",
            "Code review comments addressed. Ready for another look.",
            "Performance tests look good - P95 is under 200ms.",
            "Need to sync with backend team on this change.",
        ],
        "Product": [
            "Updated the PRD based on stakeholder feedback.",
            "User research findings suggest we should adjust the approach.",
            "Design is in progress - should have mockups by Thursday.",
            "Got alignment from the leadership team.",
            "Need input from engineering on feasibility.",
        ],
        "Marketing": [
            "First draft is ready for review.",
            "Creative team is working on the assets.",
            "Legal approved the copy.",
            "A/B test results are in - variant B performed better.",
            "Coordinating with social team on timing.",
        ],
        "Sales": [
            "Had a good call - they're interested.",
            "Proposal sent. Waiting on their feedback.",
            "They asked for a technical deep dive. @engineering can you join?",
            "Pricing discussion in progress.",
            "Decision maker is on vacation until next week.",
        ],
        "Customer Success": [
            "Customer confirmed the issue. Working on reproduction.",
            "Found a workaround - shared with the customer.",
            "Escalating to engineering for further investigation.",
            "Training session scheduled for next Tuesday.",
            "Customer is happy with the progress.",
        ],
        "Operations": [
            "Halfway through the review.",
            "Found some discrepancies - investigating.",
            "Waiting on approval from finance.",
            "Vendor responded with updated pricing.",
            "Documentation is being updated.",
        ],
    },
    "closing": {
        "Engineering": [
            "Done! Deployed to production. ✅",
            "Completed and merged. Closing this out.",
            "All tests passing, documentation updated. Ship it! 🚀",
            "Feature is live. Will monitor for issues.",
            "Resolved. Root cause was a race condition in the queue processor.",
        ],
        "Product": [
            "Requirements finalized and handed off to engineering.",
            "Complete! Ready for development.",
            "Stakeholders signed off. Moving forward.",
        ],
        "Marketing": [
            "Campaign is live! 🎉",
            "Published and promoted. Tracking results.",
            "All assets delivered. Closing this out.",
        ],
        "Sales": [
            "Deal closed! 🎉",
            "Contract signed and sent to legal.",
            "Customer decided to move forward. Win!",
        ],
        "Customer Success": [
            "Issue resolved. Customer confirmed they're all set.",
            "Implementation complete. Customer is live!",
            "Training delivered successfully. Great feedback.",
        ],
        "Operations": [
            "Processed and complete.",
            "All items reviewed and approved.",
            "Done! Updated the relevant documentation.",
        ],
    },
    "question": {
        "Engineering": [
            "Quick question - should we handle the edge case where the user is not authenticated?",
            "Do we need to maintain backward compatibility with v1?",
            "What's the expected behavior if the API rate limit is hit?",
        ],
        "Product": [
            "What's the priority for this relative to the Q4 roadmap?",
            "Do we have user feedback to support this direction?",
            "Who's the target persona for this feature?",
        ],
        "Marketing": [
            "What's our target audience for this campaign?",
            "Do we have budget approved for paid promotion?",
            "What's the key message we want to convey?",
        ],
        "Sales": [
            "What's their budget timeline?",
            "Who else is involved in the decision?",
            "Any competitive pressure we should know about?",
        ],
        "Customer Success": [
            "Is this affecting other customers as well?",
            "What's the business impact for them?",
            "Do they have a workaround in the meantime?",
        ],
        "Operations": [
            "What's the deadline for this?",
            "Who needs to approve this?",
            "Any dependencies we should be aware of?",
        ],
    },
}


def get_fallback_comment(
    department: str,
    position: str = "middle",
    count: int = 1
) -> List[str]:
    """
    Get fallback comments when LLM is unavailable.
    
    Args:
        department: Department name.
        position: Position in conversation (first, middle, closing, question)
        count: Number of comments to return.
        
    Returns:
        List of comment strings.
    """
    import random
    
    position_templates = FALLBACK_COMMENT_TEMPLATES.get(position, FALLBACK_COMMENT_TEMPLATES["middle"])
    dept_templates = position_templates.get(department, position_templates.get("Operations", []))
    
    if not dept_templates:
        return ["Updated."] * count
    
    # Select random comments without replacement if possible
    if count <= len(dept_templates):
        return random.sample(dept_templates, count)
    else:
        # Need to repeat some
        return random.choices(dept_templates, k=count)


# Status update templates for system-generated comments
STATUS_UPDATE_TEMPLATES = {
    "assigned": [
        "Assigned to {assignee}",
        "{assignee} is now working on this",
    ],
    "due_date_set": [
        "Due date set to {date}",
        "Target completion: {date}",
    ],
    "due_date_changed": [
        "Due date changed from {old_date} to {new_date}",
        "Deadline updated to {new_date}",
    ],
    "completed": [
        "Marked as complete",
        "Task completed ✅",
    ],
    "reopened": [
        "Reopened this task",
        "Task marked as incomplete",
    ],
    "moved": [
        "Moved to {section}",
        "Section changed to {section}",
    ],
    "priority_changed": [
        "Priority updated to {priority}",
        "Changed priority: {priority}",
    ],
}


def get_status_update_comment(
    update_type: str,
    **kwargs
) -> str:
    """
    Get a status update comment for system actions.
    
    Args:
        update_type: Type of update (assigned, due_date_set, etc.)
        **kwargs: Values to fill in the template.
        
    Returns:
        Status update comment string.
    """
    import random
    
    templates = STATUS_UPDATE_TEMPLATES.get(update_type, ["Updated"])
    template = random.choice(templates)
    
    try:
        return template.format(**kwargs)
    except KeyError:
        return template

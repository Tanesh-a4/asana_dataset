"""
LLM prompts for generating realistic task descriptions.
"""

from typing import Dict, List


TASK_DESCRIPTION_SYSTEM_PROMPT = """You are an expert at generating realistic task descriptions for a B2B SaaS company's project management system (Asana).

The company is a mid-to-large B2B SaaS business (5,000-10,000 employees) with departments including Engineering, Product, Marketing, Sales, Customer Success, and Operations.

Generate task descriptions that:
1. Provide clear context and acceptance criteria
2. Use appropriate markdown formatting:
   - Headers for sections
   - Bullet points for lists
   - Code blocks for technical content (Engineering)
   - Bold/italic for emphasis
3. Match the department's terminology and concerns
4. Range from brief (1-2 sentences) to detailed (multiple sections)
5. Include realistic details like:
   - Technical specifications for Engineering
   - User stories and metrics for Product
   - Campaign goals and targets for Marketing
   - Deal context for Sales
   - Customer details for Customer Success

Structure examples:
- Brief: "Update the API endpoint to return pagination metadata."
- Medium: "## Objective\n\nImplement rate limiting for the public API.\n\n## Requirements\n- 100 requests per minute per API key\n- Return 429 status with retry-after header\n- Log rate limit events to monitoring"
- Detailed: Full PRD-style with background, requirements, acceptance criteria, and notes
"""


TASK_DESCRIPTION_USER_PROMPT_TEMPLATE = """Generate a task description for:
- Task Name: {task_name}
- Department: {department}
- Project Type: {project_type}
- Detail Level: {detail_level}

Context: {context}

Return ONLY the description text in markdown format, no extra explanation."""


def generate_task_description_prompt(
    task_name: str,
    department: str,
    project_type: str,
    detail_level: str = "medium",
    context: str = ""
) -> Dict[str, str]:
    """
    Generate a prompt for task description generation.
    
    Args:
        task_name: The task name.
        department: Department name.
        project_type: Type of project.
        detail_level: "brief", "medium", or "detailed"
        context: Additional context.
        
    Returns:
        Dict with 'system' and 'user' prompt strings.
    """
    context_str = context if context else f"A {project_type} project in the {department} department."
    
    user_prompt = TASK_DESCRIPTION_USER_PROMPT_TEMPLATE.format(
        task_name=task_name,
        department=department,
        project_type=project_type,
        detail_level=detail_level,
        context=context_str
    )
    
    return {
        "system": TASK_DESCRIPTION_SYSTEM_PROMPT,
        "user": user_prompt
    }


# Fallback description templates when LLM is unavailable
FALLBACK_DESCRIPTION_TEMPLATES = {
    "Engineering": {
        "brief": [
            "Implement the changes as discussed in the design doc.",
            "Fix the bug reported in issue #{number}.",
            "Update the component to use the new API.",
            "Add error handling for edge cases.",
            "Refactor for better maintainability.",
        ],
        "medium": [
            """## Overview

Implement {feature_name} functionality.

## Requirements
- Follow existing code patterns
- Add unit tests for new functionality
- Update API documentation

## Technical Notes
- Consider performance implications
- Ensure backward compatibility
""",
            """## Bug Fix

Address the issue reported where {issue_description}.

## Steps to Reproduce
1. Navigate to the affected area
2. Perform the triggering action
3. Observe the incorrect behavior

## Expected Behavior
The system should handle this case correctly without errors.
""",
        ],
        "detailed": [
            """## Background

This task addresses technical debt identified during our Q{quarter} code review.

## Problem Statement

The current implementation has the following issues:
- Performance degrades under load
- Error handling is inconsistent
- Test coverage is below target

## Proposed Solution

### Architecture Changes
- Implement caching layer
- Add circuit breaker pattern
- Standardize error responses

### Implementation Details
```
// Pseudocode for the new approach
function handleRequest(req) {
    if (cache.has(req.key)) {
        return cache.get(req.key);
    }
    // Process and cache result
}
```

## Acceptance Criteria
- [ ] All existing tests pass
- [ ] New tests added for changed functionality
- [ ] Performance benchmark shows improvement
- [ ] Documentation updated

## Notes
- Coordinate with DevOps for deployment
- Monitor metrics post-deployment
"""
        ]
    },
    "Product": {
        "brief": [
            "Review and provide feedback on the current design.",
            "Update the requirements based on stakeholder input.",
            "Prioritize the feature backlog for next sprint.",
        ],
        "medium": [
            """## User Story

As a {user_type}, I want to {action} so that {benefit}.

## Success Metrics
- Adoption rate target: 25%
- User satisfaction score: 4+/5
- Reduction in support tickets: 15%

## Design Notes
See attached wireframes for the proposed UI.
""",
        ],
        "detailed": [
            """## Product Requirements Document

### Executive Summary
This feature enables {capability_description}.

### Problem Statement
Users currently experience friction when {pain_point}.

### Proposed Solution
Implement {solution_description}.

### User Personas
- **Primary**: Power users who {behavior}
- **Secondary**: New users exploring the platform

### Requirements
| ID | Requirement | Priority |
|----|-------------|----------|
| R1 | {req_1} | P0 |
| R2 | {req_2} | P1 |

### Success Metrics
- Adoption: 30% of active users within 60 days
- Engagement: 2x weekly usage
- NPS improvement: +5 points

### Timeline
- Design: Week 1-2
- Development: Week 3-6
- QA: Week 7
- Launch: Week 8
"""
        ]
    },
    "Marketing": {
        "brief": [
            "Draft the copy for the new campaign.",
            "Review creative assets for brand consistency.",
            "Schedule social posts for the week.",
        ],
        "medium": [
            """## Campaign Brief

**Objective**: {campaign_objective}

**Target Audience**: {audience_description}

**Key Messages**:
1. {message_1}
2. {message_2}

**Deliverables**:
- Landing page
- Email sequence (3 emails)
- Social posts (5 per platform)
"""
        ],
        "detailed": [
            """## Marketing Campaign Plan

### Campaign Overview
**Name**: {campaign_name}
**Duration**: {start_date} - {end_date}
**Budget**: ${budget}

### Objectives
- Generate {lead_target} MQLs
- Achieve {engagement_target}% email open rate
- Drive {traffic_target} unique visitors

### Target Audience
| Segment | Description | Size |
|---------|-------------|------|
| Primary | {primary_segment} | {size_1} |
| Secondary | {secondary_segment} | {size_2} |

### Channel Strategy
1. **Email**: Nurture sequence targeting existing leads
2. **Social**: Organic and paid promotion
3. **Content**: Blog posts and thought leadership
4. **Events**: Webinar series

### Creative Requirements
- Hero image: 1920x1080
- Email banners: 600x200
- Social: Platform-specific dimensions

### Measurement Plan
Track in marketing dashboard:
- Impressions and reach
- CTR by channel
- Conversion rate
- ROI calculation
"""
        ]
    },
    "Sales": {
        "brief": [
            "Follow up with the prospect after the demo.",
            "Prepare materials for the upcoming meeting.",
            "Update CRM with latest activity.",
        ],
        "medium": [
            """## Opportunity Notes

**Account**: {company_name}
**Contact**: {contact_name}
**Stage**: {deal_stage}

**Key Information**:
- Budget: ${budget}
- Timeline: {timeline}
- Decision Maker: {decision_maker}

**Next Steps**:
1. Send proposal by {date}
2. Schedule technical review
3. Follow up on procurement process
"""
        ],
        "detailed": [
            """## Account Plan

### Account Overview
**Company**: {company_name}
**Industry**: {industry}
**Employee Count**: {employee_count}
**Current Spend**: ${current_spend}

### Opportunity Details
| Field | Value |
|-------|-------|
| Deal Size | ${deal_size} |
| Close Date | {close_date} |
| Probability | {probability}% |

### Stakeholder Map
- **Champion**: {champion_name} - {champion_role}
- **Economic Buyer**: {buyer_name} - {buyer_role}
- **Blocker**: {blocker_name} - {blocker_role}

### Competition
- **Competitor A**: Strong in {area_1}
- **Competitor B**: Lower price point

### Win Strategy
1. Demonstrate ROI through case studies
2. Address technical concerns with POC
3. Leverage executive sponsorship

### Risk Mitigation
- Budget freeze: Offer flexible payment terms
- Timeline slip: Propose phased implementation
"""
        ]
    },
    "Customer Success": {
        "brief": [
            "Check in with the customer about their experience.",
            "Resolve the support ticket promptly.",
            "Document the solution for future reference.",
        ],
        "medium": [
            """## Customer Health Check

**Account**: {company_name}
**CSM**: {csm_name}
**Health Score**: {health_score}

**Recent Activity**:
- Login frequency: {login_frequency}
- Feature adoption: {adoption_percentage}%
- Support tickets: {ticket_count}

**Action Items**:
1. Schedule QBR
2. Address adoption gaps
3. Identify expansion opportunities
"""
        ],
        "detailed": [
            """## Quarterly Business Review Prep

### Account Summary
- **Customer**: {company_name}
- **Contract Value**: ${contract_value}
- **Renewal Date**: {renewal_date}
- **Health Score**: {health_score}/100

### Usage Metrics
| Metric | Current | Target | Status |
|--------|---------|--------|--------|
| MAU | {mau} | {mau_target} | {status} |
| Feature Adoption | {adoption}% | 80% | {status} |
| NPS | {nps} | 50+ | {status} |

### Achievements This Quarter
- Completed onboarding ahead of schedule
- Trained 150 users
- Resolved 12 support tickets

### Challenges
- Low adoption of advanced features
- Delayed expansion due to budget

### Recommendations
1. Advanced training workshop
2. Executive alignment call
3. Custom integration support

### Expansion Opportunity
- Additional seats: {seat_count}
- New modules: {modules}
- Estimated value: ${expansion_value}
"""
        ]
    },
    "Operations": {
        "brief": [
            "Process the request as per policy.",
            "Update the documentation with changes.",
            "Coordinate with relevant teams.",
        ],
        "medium": [
            """## Process Update

**Objective**: {objective}

**Scope**: {scope}

**Timeline**: {timeline}

**Key Stakeholders**:
- {stakeholder_1}
- {stakeholder_2}

**Dependencies**:
- {dependency_1}
- {dependency_2}
"""
        ],
        "detailed": [
            """## Operational Initiative

### Overview
This initiative aims to improve {area} efficiency.

### Current State
- Process time: {current_time}
- Error rate: {error_rate}%
- Cost: ${current_cost}

### Target State
- Process time: {target_time}
- Error rate: {target_error_rate}%
- Cost: ${target_cost}

### Implementation Plan
| Phase | Activities | Owner | Timeline |
|-------|------------|-------|----------|
| 1 | Assessment | {owner_1} | Week 1 |
| 2 | Design | {owner_2} | Week 2-3 |
| 3 | Implementation | {owner_3} | Week 4-6 |
| 4 | Validation | {owner_4} | Week 7 |

### Resources Required
- Budget: ${budget}
- Headcount: {headcount}
- Tools: {tools}

### Risk Assessment
| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| {risk_1} | Medium | High | {mitigation_1} |

### Success Criteria
- [ ] Process time reduced by 30%
- [ ] Error rate below 2%
- [ ] Positive stakeholder feedback
"""
        ]
    }
}


def get_fallback_description(
    task_name: str,
    department: str,
    detail_level: str = "medium"
) -> str:
    """
    Get a fallback description when LLM is unavailable.
    
    Args:
        task_name: The task name.
        department: Department name.
        detail_level: "brief", "medium", or "detailed"
        
    Returns:
        Task description text.
    """
    import random
    
    dept_templates = FALLBACK_DESCRIPTION_TEMPLATES.get(
        department, 
        FALLBACK_DESCRIPTION_TEMPLATES["Operations"]
    )
    
    templates = dept_templates.get(detail_level, dept_templates.get("medium", []))
    
    if not templates:
        return f"Complete the task: {task_name}"
    
    template = random.choice(templates)
    
    # Fill in placeholders with generic values
    fillers = {
        "number": str(random.randint(1000, 9999)),
        "feature_name": "the requested feature",
        "issue_description": "the system behaves unexpectedly",
        "quarter": str(random.randint(1, 4)),
        "user_type": "user",
        "action": "complete this workflow efficiently",
        "benefit": "I can achieve my goals faster",
        "capability_description": "enhanced user experience",
        "pain_point": "completing common tasks",
        "solution_description": "a streamlined workflow",
        "behavior": "use the platform daily",
        "req_1": "Core functionality works correctly",
        "req_2": "Edge cases are handled gracefully",
        "campaign_objective": "increase brand awareness",
        "audience_description": "mid-market decision makers",
        "message_1": "Key value proposition",
        "message_2": "Differentiation point",
        "campaign_name": "Q4 Growth Campaign",
        "start_date": "2024-10-01",
        "end_date": "2024-12-31",
        "budget": str(random.randint(10, 100) * 1000),
        "lead_target": str(random.randint(100, 500)),
        "engagement_target": str(random.randint(15, 30)),
        "traffic_target": str(random.randint(1000, 10000)),
        "primary_segment": "Enterprise IT leaders",
        "secondary_segment": "Mid-market operations",
        "size_1": "5,000",
        "size_2": "15,000",
        "company_name": "Acme Corporation",
        "contact_name": "John Smith",
        "deal_stage": "Negotiation",
        "timeline": "Q4 2024",
        "decision_maker": "VP of Operations",
        "date": "Friday",
        "industry": "Technology",
        "employee_count": "500-1000",
        "current_spend": "50,000",
        "deal_size": "75,000",
        "close_date": "2024-12-15",
        "probability": "60",
        "champion_name": "Jane Doe",
        "champion_role": "Director",
        "buyer_name": "Bob Wilson",
        "buyer_role": "VP",
        "blocker_name": "IT Review Board",
        "blocker_role": "Technical Evaluation",
        "area_1": "integration",
        "csm_name": "Customer Success Manager",
        "health_score": "75",
        "login_frequency": "Daily",
        "adoption_percentage": "65",
        "ticket_count": "3",
        "contract_value": "100,000",
        "renewal_date": "2025-03-01",
        "mau": "450",
        "mau_target": "500",
        "status": "🟡",
        "adoption": "65",
        "nps": "42",
        "seat_count": "50",
        "modules": "Analytics, Reporting",
        "expansion_value": "25,000",
        "objective": "streamline operations",
        "scope": "company-wide",
        "area": "operational",
        "current_time": "5 days",
        "error_rate": "8",
        "current_cost": "50,000",
        "target_time": "3 days",
        "target_error_rate": "2",
        "target_cost": "35,000",
        "owner_1": "Project Lead",
        "owner_2": "Process Team",
        "owner_3": "Implementation Team",
        "owner_4": "QA Team",
        "headcount": "3 FTE",
        "tools": "Process automation platform",
        "risk_1": "Resource availability",
        "mitigation_1": "Early resource allocation",
        "stakeholder_1": "Department heads",
        "stakeholder_2": "Finance team",
        "dependency_1": "Budget approval",
        "dependency_2": "System access",
    }
    
    description = template
    for key, value in fillers.items():
        description = description.replace("{" + key + "}", value)
    
    return description

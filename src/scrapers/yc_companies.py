"""
Y Combinator company name patterns for realistic team/project naming.

Uses patterns from YC companies for realistic B2B SaaS naming.
"""

import json
import random
from pathlib import Path
from typing import List, Optional, Dict
import logging

logger = logging.getLogger(__name__)


# Sample YC-style company names for different industries
# These are patterns, not actual YC companies
YC_STYLE_NAMES = {
    "b2b_saas": [
        "Stripe", "Retool", "Segment", "Amplitude", "Mixpanel",
        "Figma", "Notion", "Linear", "Vercel", "Supabase",
        "PostHog", "Railway", "Render", "Fly.io", "PlanetScale",
        "Clerk", "Resend", "Inngest", "Trigger.dev", "Upstash",
    ],
    "fintech": [
        "Plaid", "Brex", "Mercury", "Ramp", "Gusto",
        "Deel", "Airwallex", "Coinbase", "Rippling", "Remote",
    ],
    "healthcare": [
        "Ro", "Nurx", "Truepill", "Alto", "Curology",
        "Maven", "Cerebral", "Headway", "Spring Health", "Lyra",
    ],
    "devtools": [
        "GitLab", "CircleCI", "LaunchDarkly", "Datadog", "Snyk",
        "Sentry", "Grafana", "HashiCorp", "Docker", "Pulumi",
    ],
}

# Team name patterns by department
DEPARTMENT_TEAMS = {
    "engineering": [
        "Platform", "Infrastructure", "Frontend", "Backend", "Mobile",
        "DevOps", "SRE", "Security", "Data", "ML/AI",
        "API", "Core", "Growth", "Integrations", "Developer Experience",
        "Quality", "Architecture", "Cloud", "Embedded", "Systems",
    ],
    "product": [
        "Product", "Design", "UX Research", "Product Analytics", "Product Ops",
        "Growth Product", "Platform Product", "Enterprise Product", "Consumer Product",
    ],
    "marketing": [
        "Marketing", "Brand", "Content", "Demand Gen", "Product Marketing",
        "Growth Marketing", "Field Marketing", "Events", "Communications", "PR",
        "Social Media", "SEO", "Performance Marketing", "Partner Marketing",
    ],
    "sales": [
        "Sales", "SDR", "Account Executive", "Enterprise Sales", "SMB Sales",
        "Sales Ops", "Revenue Operations", "Customer Success", "Solutions Engineering",
        "Sales Enablement", "Partnerships", "Channel Sales",
    ],
    "operations": [
        "Operations", "Finance", "Legal", "HR", "People Ops",
        "Recruiting", "Office", "IT", "Procurement", "Business Ops",
        "Strategy", "Data Analytics", "Corporate Development",
    ],
    "customer": [
        "Customer Support", "Customer Success", "Customer Experience",
        "Technical Support", "Implementation", "Onboarding", "Account Management",
    ],
}

# Project name patterns
PROJECT_PATTERNS = {
    "engineering": [
        "{version} Release", "{feature} Implementation", "{system} Migration",
        "{component} Redesign", "Performance Optimization Q{quarter}",
        "Security Audit {year}", "Infrastructure Upgrade", "API v{version}",
        "{integration} Integration", "Monitoring & Observability",
        "Developer Portal", "SDK Development", "Load Testing",
        "Database Optimization", "Microservices Refactor",
    ],
    "product": [
        "{feature} Launch", "User Research Q{quarter}", "Roadmap {year}",
        "Feature Discovery", "Competitive Analysis", "Customer Feedback",
        "Product Analytics Setup", "A/B Testing Framework", "Onboarding Flow",
        "Mobile App v{version}", "Dashboard Redesign", "Pricing Update",
    ],
    "marketing": [
        "{campaign} Campaign", "Brand Refresh {year}", "Website Redesign",
        "Content Calendar Q{quarter}", "Product Launch {product}",
        "Event: {event}", "Webinar Series", "Case Study Development",
        "SEO Optimization", "Email Nurture Sequence", "Social Strategy",
        "Competitive Positioning", "Analyst Relations", "PR Campaign",
    ],
    "sales": [
        "Q{quarter} Pipeline", "Enterprise Push {year}", "Territory Planning",
        "Sales Kickoff {year}", "Demo Environment", "Pricing & Packaging",
        "Sales Playbook", "Competitive Battlecards", "Customer References",
        "Partner Program", "Channel Development", "Account Planning",
    ],
    "operations": [
        "Annual Planning {year}", "Budget Q{quarter}", "Compliance Audit",
        "Vendor Evaluation", "Office Expansion", "Policy Update",
        "Benefits Review", "Compensation Planning", "Headcount Planning",
        "Tool Consolidation", "Process Documentation", "OKR Tracking Q{quarter}",
    ],
    "customer": [
        "Customer Health Monitoring", "Support Ticket Backlog",
        "Knowledge Base Update", "Customer Onboarding Revamp",
        "NPS Survey Q{quarter}", "Churn Analysis", "Success Metrics",
        "Implementation Playbook", "Customer Training Program",
    ],
}

# Feature/component names for engineering projects
ENGINEERING_COMPONENTS = [
    "Authentication", "Authorization", "Payments", "Notifications",
    "Search", "Analytics", "Reporting", "Dashboard", "Admin Panel",
    "API Gateway", "Data Pipeline", "Cache Layer", "Message Queue",
    "User Management", "Billing", "Integrations", "Webhooks",
    "File Storage", "Email Service", "Audit Log", "Settings",
]

# Integration names
INTEGRATIONS = [
    "Slack", "Salesforce", "HubSpot", "Zendesk", "Jira",
    "GitHub", "GitLab", "Zapier", "Okta", "Google Workspace",
    "Microsoft 365", "AWS", "Datadog", "Segment", "Amplitude",
]

# Campaign names
CAMPAIGN_NAMES = [
    "Spring", "Summer", "Fall", "Winter", "New Year",
    "Product Hunt", "Launch Week", "Anniversary", "Black Friday",
    "Growth", "Enterprise", "SMB", "Startup", "Developer",
]

# Event names
EVENT_NAMES = [
    "User Conference", "Partner Summit", "Developer Day",
    "Roadshow", "Workshop", "Hackathon", "Meetup", "Webinar",
]


class YCCompanyScraper:
    """
    Generates realistic company and team names based on YC patterns.
    """
    
    def __init__(self, cache_dir: Optional[Path] = None):
        self.cache_dir = Path(cache_dir) if cache_dir else None
        self.company_names = YC_STYLE_NAMES
        self.department_teams = DEPARTMENT_TEAMS
        self.project_patterns = PROJECT_PATTERNS
        
        if self.cache_dir:
            self._load_cached_data()
    
    def _load_cached_data(self):
        """Load extended data from cache if available."""
        if not self.cache_dir:
            return
            
        companies_file = self.cache_dir / "yc_companies.json"
        
        try:
            if companies_file.exists():
                with open(companies_file) as f:
                    data = json.load(f)
                    if "companies" in data:
                        self.company_names.update(data["companies"])
        except Exception as e:
            logger.warning(f"Failed to load cached company data: {e}")
    
    def get_team_names(self, department: str, count: int = 1) -> List[str]:
        """
        Get team names for a department.
        
        Args:
            department: Department name
            count: Number of team names
            
        Returns:
            List of team names
        """
        dept_key = department.lower().replace(" ", "_")
        
        # Find matching department or use default
        teams = self.department_teams.get(dept_key)
        if not teams:
            # Try partial match
            for key, value in self.department_teams.items():
                if key in dept_key or dept_key in key:
                    teams = value
                    break
        
        if not teams:
            teams = self.department_teams.get("operations", ["Team"])
        
        # Select random teams (without replacement if possible)
        if count >= len(teams):
            return teams
        return random.sample(teams, count)
    
    def get_project_name(
        self,
        department: str,
        year: int = 2026,
        quarter: int = 1,
        version: str = "2.0"
    ) -> str:
        """
        Generate a project name for a department.
        
        Args:
            department: Department name
            year: Current year for template
            quarter: Current quarter for template
            version: Version string for template
            
        Returns:
            Project name string
        """
        dept_key = department.lower().replace(" ", "_")
        
        # Find matching patterns
        patterns = self.project_patterns.get(dept_key)
        if not patterns:
            for key, value in self.project_patterns.items():
                if key in dept_key or dept_key in key:
                    patterns = value
                    break
        
        if not patterns:
            patterns = self.project_patterns.get("operations", ["{year} Project"])
        
        # Select and fill template
        pattern = random.choice(patterns)
        
        # Fill in template variables
        replacements = {
            "{year}": str(year),
            "{quarter}": str(quarter),
            "{version}": version,
            "{feature}": random.choice(ENGINEERING_COMPONENTS),
            "{system}": random.choice(ENGINEERING_COMPONENTS),
            "{component}": random.choice(ENGINEERING_COMPONENTS),
            "{integration}": random.choice(INTEGRATIONS),
            "{campaign}": random.choice(CAMPAIGN_NAMES),
            "{event}": random.choice(EVENT_NAMES),
            "{product}": random.choice(ENGINEERING_COMPONENTS),
        }
        
        for key, value in replacements.items():
            pattern = pattern.replace(key, value)
        
        return pattern
    
    def get_all_departments(self) -> List[str]:
        """Get list of all department names."""
        return list(self.department_teams.keys())


# Singleton instance
_company_scraper: Optional[YCCompanyScraper] = None


def get_company_names(cache_dir: Optional[Path] = None) -> YCCompanyScraper:
    """Get or create the company name generator singleton."""
    global _company_scraper
    if _company_scraper is None:
        _company_scraper = YCCompanyScraper(cache_dir)
    return _company_scraper

# Asana RL Environment Seed Data Generator

A comprehensive system for generating realistic, high-quality seed data that simulates an enterprise Asana workspace. This data is designed for training and evaluating reinforcement learning models for computer-use AI agents.

## Overview

This project generates a realistic Asana workspace simulation for a B2B SaaS company with 5,000-10,000 employees, including:

- **1 Organization/Workspace** with realistic company metadata
- **50+ Teams** across Engineering, Product, Marketing, Sales, Operations, and HR departments
- **5,000-10,000 Users** with realistic name distributions based on US Census data
- **200+ Projects** with department-appropriate naming and structure
- **10,000+ Tasks** with realistic descriptions, due dates, and completion patterns
- **Subtasks, Comments, Custom Fields, Tags, and Attachments**

## Features

- **Evidence-Based Distributions**: Task completion rates, due date patterns, and team sizes based on industry research
- **Realistic Text Content**: LLM-generated task names and descriptions tailored to department context
- **Temporal Consistency**: All timestamps maintain logical ordering (created_at < modified_at < completed_at)
- **Relational Integrity**: Full foreign key relationships and business logic constraints
- **Configurable Scale**: Adjust company size, date ranges, and entity counts via configuration

## Quick Start

### Prerequisites

- Python 3.10+
- OpenAI API key (for LLM-generated content) OR Anthropic API key

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd scaler

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your API keys and settings
```

### Configuration

Edit `.env` to customize:

```env
# LLM Provider (openai or anthropic)
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key-here
# OR
ANTHROPIC_API_KEY=your-key-here

# Scale Configuration
EMPLOYEE_COUNT=7500
HISTORY_MONTHS=6

# Output
DATABASE_PATH=output/asana_simulation.sqlite
```

### Generate Data

```bash
# Run the full generation pipeline
python src/main.py

# Or run with custom configuration
python src/main.py --employees 5000 --months 12

# Generate specific entities only
python src/main.py --only users,teams,projects
```

### Output

The generated SQLite database will be saved to `output/asana_simulation.sqlite`.

## Project Structure

```
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── schema.sql                   # Complete DDL for SQLite
├── .env.example                 # Environment configuration template
├── src/
│   ├── main.py                  # Entry point / orchestration
│   ├── config.py                # Configuration management
│   ├── database.py              # Database connection and initialization
│   ├── scrapers/                # Modules for fetching external data
│   │   ├── __init__.py
│   │   ├── yc_companies.py      # Y Combinator company scraper
│   │   ├── census_names.py      # US Census name data
│   │   └── asana_templates.py   # Asana project templates
│   ├── generators/              # Data generation logic
│   │   ├── __init__.py
│   │   ├── base.py              # Base generator class
│   │   ├── workspace.py         # Workspace/organization generator
│   │   ├── teams.py             # Team generator
│   │   ├── users.py             # User generator
│   │   ├── projects.py          # Project generator
│   │   ├── sections.py          # Section generator
│   │   ├── tasks.py             # Task generator
│   │   ├── subtasks.py          # Subtask generator
│   │   ├── comments.py          # Comment/story generator
│   │   ├── custom_fields.py     # Custom field generator
│   │   ├── tags.py              # Tag generator
│   │   └── attachments.py       # Attachment generator
│   ├── models/                  # Data models (Pydantic)
│   │   ├── __init__.py
│   │   └── entities.py          # All entity models
│   └── utils/                   # Helpers
│       ├── __init__.py
│       ├── gid.py               # GID generation utilities
│       ├── dates.py             # Date/time generation
│       ├── distributions.py     # Statistical distributions
│       └── llm.py               # LLM API wrapper
├── prompts/                     # LLM prompts
│   ├── task_names.txt           # Task name generation prompts
│   ├── task_descriptions.txt    # Task description prompts
│   └── comments.txt             # Comment generation prompts
├── data/                        # Cached/scraped data
│   ├── surnames.csv             # Census surname data
│   ├── firstnames.csv           # SSA first name data
│   └── yc_companies.json        # Cached YC company data
└── output/
    └── asana_simulation.sqlite  # Final database
```

## Database Schema

The schema models all core Asana entities with realistic relationships:

| Table                   | Description               | Approximate Rows |
| ----------------------- | ------------------------- | ---------------- |
| `workspaces`          | Top-level organization    | 1                |
| `teams`               | Department teams          | 50-100           |
| `users`               | Employee accounts         | 5,000-10,000     |
| `team_memberships`    | User-team associations    | 15,000-30,000    |
| `projects`            | Project containers        | 200-500          |
| `project_memberships` | User-project associations | 2,000-5,000      |
| `sections`            | Project subdivisions      | 800-2,000        |
| `tasks`               | Work items                | 10,000-25,000    |
| `task_projects`       | Task-project associations | 10,000-25,000    |
| `stories`             | Comments and activity     | 20,000-50,000    |
| `custom_fields`       | Field definitions         | 50-100           |
| `custom_field_values` | Field values on tasks     | 30,000-75,000    |
| `tags`                | Labels                    | 100-200          |
| `task_tags`           | Task-tag associations     | 5,000-15,000     |
| `attachments`         | File references           | 2,000-5,000      |

## Data Generation Methodology

### User Names

- **Source**: US Census 2010 surname data + SSA baby name data
- **Method**: Weighted random selection matching real demographic distributions

### Company/Team Names

- **Source**: Y Combinator company directory patterns
- **Method**: Industry-appropriate team naming (Engineering, Product, Marketing, etc.)

### Task Names & Descriptions

- **Source**: LLM generation with department-specific prompts
- **Method**: Few-shot prompting with Asana template patterns

### Temporal Distributions

- **Due Dates**: 25% within 1 week, 40% within 1 month, 20% 1-3 months, 15% no due date
- **Completion**: Log-normal distribution for cycle times (1-14 days typical)
- **Creation**: Higher rates Mon-Wed, following realistic work patterns

### Completion Rates

- Sprint projects: 70-85%
- Bug tracking: 60-70%
- Ongoing projects: 40-50%

## Validation

Run validation checks on the generated database:

```bash
python src/validate.py output/asana_simulation.sqlite
```

This verifies:

- Referential integrity
- Temporal consistency
- Distribution alignment with targets
- No orphaned records

## Acknowledgments

- Asana API documentation for entity modeling
- US Census Bureau for demographic data
- Y Combinator for company naming patterns

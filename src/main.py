"""
Main entry point for Asana seed data generation.

Orchestrates the full pipeline from workspace creation to final output.
"""

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.settings import Settings
from src.database import create_database
from src.generators import (
    WorkspaceGenerator,
    TeamGenerator,
    UserGenerator,
    ProjectGenerator,
    SectionGenerator,
    TaskGenerator,
    SubtaskGenerator,
    CommentGenerator,
    CustomFieldGenerator,
    TagGenerator,
    AttachmentGenerator,
)


def format_duration(seconds: float) -> str:
    """Format seconds as human-readable duration."""
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.0f}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"


def run_pipeline(settings: Settings, verbose: bool = True):
    """
    Run the full data generation pipeline.
    
    Args:
        settings: Configuration settings.
        verbose: If True, print progress information.
    """
    start_time = time.time()
    
    if verbose:
        print("=" * 60)
        print("ASANA SEED DATA GENERATOR")
        print("=" * 60)
        print(f"Workspace: {settings.workspace_name}")
        print(f"Employees: {settings.employee_count:,}")
        print(f"Teams: {settings.team_count}")
        print(f"Output: {settings.database_path}")
        print("=" * 60 + "\n")
    
    # Validate settings
    warnings = settings.validate()
    for warning in warnings:
        print(f"Warning: {warning}")
    if warnings:
        print()
    
    # Create database
    if verbose:
        print(" Creating database...")
    db = create_database(
        output_path=settings.database_path,
        reset=True
    )
    
    # Initialize generators
    generators = {}
    
    try:
        # Step 1: Workspace
        if verbose:
            print("\n Step 1/11: Creating workspace...")
        step_start = time.time()
        
        workspace_gen = WorkspaceGenerator(settings, db.connection)
        workspace = workspace_gen.generate()[0]
        workspace_gid = workspace.gid
        
        if verbose:
            print(f"   Created workspace: {workspace.name} ({format_duration(time.time() - step_start)})")
        
        # Step 2: Teams
        if verbose:
            print("\n Step 2/11: Creating teams...")
        step_start = time.time()
        
        team_gen = TeamGenerator(settings, db.connection)
        teams = team_gen.generate(workspace_gid=workspace_gid)
        
        if verbose:
            print(f"   Created {len(teams)} teams ({format_duration(time.time() - step_start)})")
        
        # Step 3: Users
        if verbose:
            print("\n Step 3/11: Creating users...")
        step_start = time.time()
        
        user_gen = UserGenerator(settings, db.connection)
        users, memberships = user_gen.generate(
            workspace_gid=workspace_gid,
            teams=[(t.gid, t.name) for t in teams]
        )
        
        # Build team -> users mapping
        team_users = {}
        for membership in memberships:
            if membership.team_gid not in team_users:
                team_users[membership.team_gid] = []
            team_users[membership.team_gid].append(membership.user_gid)
        
        if verbose:
            print(f"   Created {len(users)} users ({format_duration(time.time() - step_start)})")
        
        # Step 4: Projects
        if verbose:
            print("\n Step 4/11: Creating projects...")
        step_start = time.time()
        
        project_gen = ProjectGenerator(settings, db.connection)
        projects, project_memberships = project_gen.generate(
            workspace_gid=workspace_gid,
            teams=[(t.gid, t.name) for t in teams],
            team_users=team_users
        )
        
        # Build project info mapping
        project_info = {
            p.gid: {
                "name": p.name,
                "team_gid": p.team_gid,
                "project_type": getattr(p, '_project_type', 'sprint')  # Will need to track this
            }
            for p in projects
        }
        
        if verbose:
            print(f"   Created {len(projects)} projects ({format_duration(time.time() - step_start)})")
        
        # Step 5: Sections
        if verbose:
            print("\n Step 5/11: Creating sections...")
        step_start = time.time()
        
        section_gen = SectionGenerator(settings, db.connection)
        
        # Build project tuples for section generator
        project_tuples = [(p.gid, p.name, p.created_at) for p in projects]
        project_sections_dict = section_gen.generate(projects=project_tuples)
        
        all_sections = []
        project_sections = {}  # project_gid -> [(section_gid, section_name)]
        for project_gid, sections in project_sections_dict.items():
            all_sections.extend(sections)
            project_sections[project_gid] = [(s.gid, s.name) for s in sections]
        
        if verbose:
            print(f"   Created {len(all_sections)} sections ({format_duration(time.time() - step_start)})")
        
        # Step 6: Tasks
        if verbose:
            print("\n Step 6/11: Creating tasks...")
        step_start = time.time()
        
        task_gen = TaskGenerator(settings, db.connection)
        # Generate tasks for ALL projects at once (generate() iterates internally)
        all_tasks, all_task_projects = task_gen.generate(
            project_sections=project_sections,
            project_info=project_info,
            team_users=team_users
        )
        
        if verbose:
            print(f"   Created {len(all_tasks)} tasks ({format_duration(time.time() - step_start)})")
        
        # Step 7: Subtasks
        if verbose:
            print("\n Step 7/11: Creating subtasks...")
        step_start = time.time()
        
        subtask_gen = SubtaskGenerator(settings, db.connection)
        
        # Get parent task info
        cursor = db.connection.cursor()
        cursor.execute("""
            SELECT DISTINCT t.gid, t.name, t.created_at, t.completed, t.assignee_gid,
                   COALESCE(tm.name, 'Operations') as department
            FROM tasks t
            LEFT JOIN task_projects tp ON t.gid = tp.task_gid
            LEFT JOIN projects p ON tp.project_gid = p.gid
            LEFT JOIN teams tm ON p.team_gid = tm.gid
            WHERE t.parent_gid IS NULL
        """)
        parent_tasks = [
            (row[0], row[1], row[2], bool(row[3]), row[4], row[5])
            for row in cursor.fetchall()
        ]
        
        subtasks = subtask_gen.generate(parent_tasks=parent_tasks)
        
        if verbose:
            print(f"   Created {len(subtasks)} subtasks ({format_duration(time.time() - step_start)})")
        
        # Step 8: Comments/Stories
        if verbose:
            print("\n Step 8/11: Creating comments...")
        step_start = time.time()
        
        comment_gen = CommentGenerator(settings, db.connection)
        
        # Get task info for comments
        cursor.execute("""
            SELECT DISTINCT t.gid, t.created_at, COALESCE(tm.name, 'Operations') as department,
                   t.completed, t.assignee_gid
            FROM tasks t
            LEFT JOIN task_projects tp ON t.gid = tp.task_gid
            LEFT JOIN projects p ON tp.project_gid = p.gid
            LEFT JOIN teams tm ON p.team_gid = tm.gid
        """)
        task_info_for_comments = [
            (row[0], row[1], row[2], bool(row[3]), row[4])
            for row in cursor.fetchall()
        ]
        
        # Build users by department
        users_by_department = {}
        for team in teams:
            dept = team.name
            users_by_department[dept] = team_users.get(team.gid, [])
        
        comments = comment_gen.generate(
            tasks=task_info_for_comments,
            users_by_department=users_by_department
        )
        
        if verbose:
            print(f"   Created {len(comments)} comments ({format_duration(time.time() - step_start)})")
        
        # Step 9: Custom Fields
        if verbose:
            print("\n  Step 9/11: Creating custom fields...")
        step_start = time.time()
        
        custom_field_gen = CustomFieldGenerator(settings, db.connection)
        
        # Get project types
        project_types = [
            (p.gid, getattr(p, '_project_type', 'sprint'))
            for p in projects
        ]
        
        # Get task-project mappings
        cursor.execute("SELECT task_gid, project_gid FROM task_projects")
        task_projects = [(row[0], row[1]) for row in cursor.fetchall()]
        
        custom_fields, enum_options, project_settings, task_values = custom_field_gen.generate(
            workspace_gid=workspace_gid,
            projects=project_types,
            tasks=task_projects
        )
        
        if verbose:
            print(f"   Created {len(custom_fields)} custom fields ({format_duration(time.time() - step_start)})")
        
        # Step 10: Tags
        if verbose:
            print("\n Step 10/11: Creating tags...")
        step_start = time.time()
        
        tag_gen = TagGenerator(settings, db.connection)
        
        # Get task departments
        cursor.execute("""
            SELECT DISTINCT t.gid, COALESCE(tm.name, 'Operations') as department
            FROM tasks t
            LEFT JOIN task_projects tp ON t.gid = tp.task_gid
            LEFT JOIN projects p ON tp.project_gid = p.gid
            LEFT JOIN teams tm ON p.team_gid = tm.gid
        """)
        task_departments = [(row[0], row[1]) for row in cursor.fetchall()]
        
        tags, task_tags = tag_gen.generate(
            workspace_gid=workspace_gid,
            tasks=task_departments,
            users=[u.gid for u in users]
        )
        
        if verbose:
            print(f"   Created {len(tags)} tags ({format_duration(time.time() - step_start)})")
        
        # Step 11: Attachments
        if verbose:
            print("\n📎 Step 11/11: Creating attachments...")
        step_start = time.time()
        
        attachment_gen = AttachmentGenerator(settings, db.connection)
        
        # Get task info for attachments
        cursor.execute("""
            SELECT DISTINCT t.gid, t.created_at, COALESCE(tm.name, 'Operations') as department
            FROM tasks t
            LEFT JOIN task_projects tp ON t.gid = tp.task_gid
            LEFT JOIN projects p ON tp.project_gid = p.gid
            LEFT JOIN teams tm ON p.team_gid = tm.gid
        """)
        task_info_for_attachments = [
            (row[0], row[1], row[2])
            for row in cursor.fetchall()
        ]
        
        attachments = attachment_gen.generate(tasks=task_info_for_attachments)
        
        if verbose:
            print(f"   Created {len(attachments)} attachments ({format_duration(time.time() - step_start)})")
        
        # Finalize
        if verbose:
            print("\n Finalizing database...")
        
        db.analyze()
        db.vacuum()
        
        # Print summary
        db.print_summary()
        
        total_time = time.time() - start_time
        
        if verbose:
            print(" Generation complete!")
            print(f"   Total time: {format_duration(total_time)}")
            print(f"   Output: {settings.database_path}")
            
            # File size
            db_size = Path(settings.database_path).stat().st_size
            if db_size > 1024 * 1024:
                size_str = f"{db_size / 1024 / 1024:.1f} MB"
            else:
                size_str = f"{db_size / 1024:.1f} KB"
            print(f"   Size: {size_str}")
    
    finally:
        db.close()


def main():
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description="Generate realistic Asana seed data for RL environment simulation"
    )
    
    parser.add_argument(
        "--employees", "-e",
        type=int,
        default=7500,
        help="Number of employees to generate (default: 7500)"
    )
    parser.add_argument(
        "--teams", "-t",
        type=int,
        default=100,
        help="Number of teams to generate (default: 100)"
    )
    parser.add_argument(
        "--output", "-o",
        type=str,
        default="output/asana_simulation.sqlite",
        help="Output database path (default: output/asana_simulation.sqlite)"
    )
    parser.add_argument(
        "--workspace-name", "-w",
        type=str,
        default="Acme Corporation",
        help="Workspace name (default: Acme Corporation)"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress progress output"
    )
    parser.add_argument(
        "--from-env",
        action="store_true",
        help="Load settings from environment variables"
    )
    
    args = parser.parse_args()
    
    # Load settings
    if args.from_env:
        settings = Settings.from_env()
    else:
        settings = Settings(
            employee_count=args.employees,
            team_count=args.teams,
            workspace_name=args.workspace_name,
        )
        
        # Parse output path
        output_path = Path(args.output)
        settings.output_dir = str(output_path.parent)
        settings.database_name = output_path.name
    
    # Run pipeline
    run_pipeline(settings, verbose=not args.quiet)


if __name__ == "__main__":
    main()

"""
Statistical distribution utilities for generating realistic data.

Provides functions for sampling from various distributions that match
real-world patterns observed in project management data.
"""

import random
from typing import List, TypeVar, Optional, Any
import numpy as np

T = TypeVar('T')


def weighted_choice(items: List[T], weights: List[float]) -> T:
    """
    Choose an item based on weights.
    
    Args:
        items: List of items to choose from.
        weights: Corresponding weights (will be normalized).
        
    Returns:
        Selected item.
    """
    if len(items) != len(weights):
        raise ValueError("Items and weights must have same length")
    
    if not items:
        raise ValueError("Cannot choose from empty list")
    
    return random.choices(items, weights=weights)[0]


def power_law_sample(
    alpha: float = 2.5,
    min_val: int = 0,
    max_val: int = 100,
    size: int = 1
) -> List[int]:
    """
    Sample from a power-law (Pareto) distribution.
    
    Used for modeling phenomena like:
    - Number of comments per task (most have few, some have many)
    - Number of followers per task
    - Task dependencies
    
    Args:
        alpha: Shape parameter (higher = more skewed toward min).
        min_val: Minimum value.
        max_val: Maximum value.
        size: Number of samples.
        
    Returns:
        List of sampled integers.
    """
    # Use Pareto distribution and scale to range
    samples = np.random.pareto(alpha, size)
    
    # Scale and shift to desired range
    scaled = min_val + (samples / (samples.max() + 1)) * (max_val - min_val)
    
    return [int(s) for s in scaled]


def log_normal_sample(
    mu: float = 0,
    sigma: float = 1,
    min_val: float = 0,
    max_val: float = float('inf'),
    size: int = 1
) -> List[float]:
    """
    Sample from a log-normal distribution.
    
    Used for modeling:
    - Task cycle times
    - Time between events
    - File sizes
    
    Args:
        mu: Mean of underlying normal distribution.
        sigma: Standard deviation of underlying normal.
        min_val: Minimum value (clamp).
        max_val: Maximum value (clamp).
        size: Number of samples.
        
    Returns:
        List of sampled floats.
    """
    samples = np.random.lognormal(mu, sigma, size)
    
    # Clamp to range
    samples = np.clip(samples, min_val, max_val)
    
    return samples.tolist()


def truncated_normal(
    mean: float,
    std: float,
    min_val: float,
    max_val: float,
    size: int = 1
) -> List[float]:
    """
    Sample from a truncated normal distribution.
    
    Args:
        mean: Distribution mean.
        std: Standard deviation.
        min_val: Lower bound.
        max_val: Upper bound.
        size: Number of samples.
        
    Returns:
        List of sampled floats.
    """
    samples = []
    
    for _ in range(size):
        while True:
            sample = np.random.normal(mean, std)
            if min_val <= sample <= max_val:
                samples.append(sample)
                break
    
    return samples


def generate_team_sizes(
    total_employees: int,
    median_size: int = 75,
    min_size: int = 5,
    max_size: int = 150
) -> List[int]:
    """
    Generate realistic team sizes that sum to approximately total employees.
    
    Uses log-normal distribution to model team sizes, which creates
    a realistic mix of small and large teams.
    
    Args:
        total_employees: Target total number of employees.
        median_size: Median team size.
        min_size: Minimum team size.
        max_size: Maximum team size.
        
    Returns:
        List of team sizes.
    """
    # Estimate number of teams needed
    estimated_teams = max(1, total_employees // median_size)
    
    # Generate team sizes using log-normal
    mu = np.log(median_size)
    sigma = 0.6  # Moderate variance
    
    team_sizes = []
    remaining = total_employees
    
    while remaining > min_size:
        # Generate a team size
        size = int(np.random.lognormal(mu, sigma))
        size = max(min_size, min(size, max_size, remaining))
        
        team_sizes.append(size)
        remaining -= size
        
        # Adjust expectation based on remaining
        if remaining < median_size * 2:
            break
    
    # Add final small team if needed
    if remaining >= min_size:
        team_sizes.append(remaining)
    elif remaining > 0 and team_sizes:
        # Distribute remaining to existing teams
        for i in range(remaining):
            team_sizes[i % len(team_sizes)] += 1
    
    return team_sizes


def generate_task_count(project_type: str, base_min: int = 15, base_max: int = 150) -> int:
    """
    Generate number of tasks for a project based on project type.
    
    Different project types have different typical task counts:
    - Sprint: 20-60 tasks
    - Bug tracking: 50-200 tasks
    - Marketing campaign: 30-80 tasks
    - Ongoing/operations: 40-120 tasks
    
    Args:
        project_type: Type of project.
        base_min: Minimum tasks.
        base_max: Maximum tasks.
        
    Returns:
        Number of tasks.
    """
    type_params = {
        "sprint": (20, 60, 35),      # min, max, median
        "bug": (50, 200, 80),
        "marketing": (30, 80, 45),
        "launch": (40, 100, 60),
        "operations": (40, 120, 70),
        "onboarding": (15, 40, 25),
        "planning": (10, 30, 18),
        "default": (base_min, base_max, (base_min + base_max) // 2)
    }
    
    params = type_params.get(project_type.lower(), type_params["default"])
    min_tasks, max_tasks, median = params
    
    # Use truncated log-normal for realistic distribution
    mu = np.log(median)
    sigma = 0.5
    
    count = int(np.random.lognormal(mu, sigma))
    count = max(min_tasks, min(count, max_tasks))
    
    return count


def should_be_completed(
    project_type: str,
    task_age_days: int,
    has_due_date: bool = True,
    is_past_due: bool = False
) -> bool:
    """
    Determine if a task should be marked as completed.
    
    Completion rates vary by:
    - Project type (sprints have higher completion)
    - Task age (older tasks more likely completed)
    - Due date status (overdue tasks often eventually completed)
    
    Args:
        project_type: Type of project.
        task_age_days: Days since task creation.
        has_due_date: Whether task has a due date.
        is_past_due: Whether due date has passed.
        
    Returns:
        True if task should be completed.
    """
    # Base completion rates by project type
    base_rates = {
        "sprint": 0.78,
        "bug": 0.65,
        "marketing": 0.70,
        "launch": 0.75,
        "operations": 0.45,
        "onboarding": 0.85,
        "planning": 0.60,
        "default": 0.55
    }
    
    base_rate = base_rates.get(project_type.lower(), base_rates["default"])
    
    # Adjust for task age (older tasks more likely completed)
    age_factor = min(1.0, task_age_days / 90)  # Plateaus at 90 days
    age_bonus = age_factor * 0.2  # Up to 20% bonus
    
    # Adjust for due date
    due_date_bonus = 0.1 if has_due_date else 0
    past_due_bonus = 0.15 if is_past_due else 0
    
    final_rate = min(0.95, base_rate + age_bonus + due_date_bonus + past_due_bonus)
    
    return random.random() < final_rate


def should_have_due_date(project_type: str) -> bool:
    """
    Determine if a task should have a due date.
    
    Args:
        project_type: Type of project.
        
    Returns:
        True if task should have a due date.
    """
    due_date_rates = {
        "sprint": 0.95,       # Almost all sprint tasks have due dates
        "bug": 0.80,          # Most bugs have target dates
        "marketing": 0.90,    # Marketing is deadline-driven
        "launch": 0.95,       # Launch tasks need dates
        "operations": 0.60,   # Ongoing work often lacks dates
        "onboarding": 0.75,   # Onboarding has some structure
        "planning": 0.70,     # Planning is moderately scheduled
        "default": 0.75
    }
    
    rate = due_date_rates.get(project_type.lower(), due_date_rates["default"])
    return random.random() < rate


def generate_comment_count(task_complexity: str = "normal") -> int:
    """
    Generate number of comments for a task using power-law distribution.
    
    Most tasks have 0-2 comments, some have many.
    
    Args:
        task_complexity: "simple", "normal", or "complex"
        
    Returns:
        Number of comments.
    """
    # Parameters for different complexity levels
    params = {
        "simple": (0, 3, 0.7),      # max, mode_weight for 0
        "normal": (10, 0.5, 0.4),
        "complex": (25, 0.3, 0.2)
    }
    
    max_comments, zero_weight, _ = params.get(task_complexity, params["normal"])
    
    # High probability of 0 comments
    if random.random() < zero_weight:
        return 0
    
    # Power-law for rest
    samples = power_law_sample(alpha=2.0, min_val=1, max_val=max_comments, size=1)
    return samples[0]


def generate_follower_count(task_importance: str = "normal") -> int:
    """
    Generate number of followers for a task.
    
    Args:
        task_importance: "low", "normal", or "high"
        
    Returns:
        Number of followers.
    """
    params = {
        "low": (0, 2),
        "normal": (0, 5),
        "high": (1, 15)
    }
    
    min_f, max_f = params.get(task_importance, params["normal"])
    
    # Most tasks have few followers
    if random.random() < 0.6:
        return min_f
    
    samples = power_law_sample(alpha=3.0, min_val=min_f, max_val=max_f, size=1)
    return samples[0]


def select_assignee_weighted(
    team_members: List[str],
    workload: dict[str, int],
    unassigned_rate: float = 0.15
) -> Optional[str]:
    """
    Select an assignee with workload balancing.
    
    Args:
        team_members: List of user GIDs in the team.
        workload: Current task count per user.
        unassigned_rate: Probability of no assignee.
        
    Returns:
        User GID or None for unassigned.
    """
    if not team_members:
        return None
    
    # Check for unassigned
    if random.random() < unassigned_rate:
        return None
    
    # Calculate inverse workload weights (lower workload = higher probability)
    max_workload = max(workload.values()) if workload else 0
    weights = []
    
    for member in team_members:
        member_workload = workload.get(member, 0)
        # Inverse weight: less work = more likely to be assigned
        weight = max(1, max_workload - member_workload + 10)
        weights.append(weight)
    
    return weighted_choice(team_members, weights)

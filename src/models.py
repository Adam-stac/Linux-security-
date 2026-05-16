"""
Data models for Linux Security Trainer
Career-focused, curriculum-driven learning system
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
from datetime import datetime, timedelta


class CareerTrack(Enum):
    CLOUD_SECURITY = "cloud_security_engineer"
    SECURITY_ENGINEER = "security_engineer"
    DEVSECOPS = "devsecops"


class Phase(Enum):
    FOUNDATION = 1
    CORE_SECURITY = 2
    ADVANCED_SECURITY = 3
    INTEGRATION = 4
    HARDENING = 5
    AUTOMATION = 6
    INCIDENT_RESPONSE = 7


class ExposureType(Enum):
    FIRST_EXPOSURE = "first_exposure"
    IMMEDIATE_VARIATION = "immediate_variation"
    SHORT_REVIEW = "short_review"
    MEDIUM_REVIEW = "medium_review"
    LONG_REVIEW = "long_review"
    MASTERY = "mastery"


class MasteryLevel(Enum):
    LEARNING = "learning"
    PRACTICING = "practicing"
    REVIEWING = "reviewing"
    MASTERED = "mastered"


@dataclass
class FilesystemPath:
    """Represents a filesystem path with security context"""
    path: str
    purpose: str
    security_significance: str
    is_critical: bool = False


@dataclass
class CareerRelevance:
    """How this task relates to different career roles"""
    cloud_security: str
    security_engineer: str
    devsecops: str


@dataclass
class EnhancedTask:
    """A fully-enriched security task"""
    # Identification
    task_id: str
    concept_id: str
    phase: Phase
    domain: str
    sequence_number: int
    
    # Educational content
    title: str
    what: str
    why: str
    when: str
    core_principle: str
    career_relevance: CareerRelevance
    
    # Practical content
    instruction: str
    command_hint: str
    
    # Filesystem context
    filesystem_paths: List[FilesystemPath]
    
    # Security context
    security_implications: List[str]
    common_mistakes: List[str]
    industry_standards: List[str]
    
    # Verification
    verification_command: str
    expected_output: str
    
    # Learning support
    hints: List[str]
    next_steps: List[str]
    
    # Metadata
    difficulty: int  # 1-5
    time_goal_minutes: int
    exposure_type: ExposureType
    prerequisites: List[str] = field(default_factory=list)
    
    # WSL compatibility
    wsl_compatible: bool = True
    wsl_notes: str = ""


@dataclass
class ConceptProgress:
    """Tracks progress for a single concept"""
    concept_id: str
    exposures_completed: int = 0
    total_exposures_planned: int = 6
    last_seen_task: int = 0
    last_seen_date: str = ""
    next_review_task: int = 0
    mastery_level: MasteryLevel = MasteryLevel.LEARNING
    retention_score: int = 0
    
    def update_exposure(self, current_task: int):
        """Record a new exposure to this concept"""
        self.exposures_completed += 1
        self.last_seen_task = current_task
        self.last_seen_date = datetime.now().isoformat()
        
        # Update mastery level
        if self.exposures_completed >= 6:
            self.mastery_level = MasteryLevel.MASTERED
        elif self.exposures_completed >= 4:
            self.mastery_level = MasteryLevel.REVIEWING
        elif self.exposures_completed >= 2:
            self.mastery_level = MasteryLevel.PRACTICING
        else:
            self.mastery_level = MasteryLevel.LEARNING
        
        # Set next review interval
        intervals = [1, 2, 8, 24, 56, 80]  # spacing in tasks
        if self.exposures_completed < len(intervals):
            self.next_review_task = current_task + intervals[self.exposures_completed]


@dataclass
class FilesystemKnowledge:
    """Tracks user's familiarity with filesystem paths"""
    path_exposures: Dict[str, int] = field(default_factory=dict)
    
    def expose_path(self, path: str):
        """Record exposure to a path"""
        self.path_exposures[path] = self.path_exposures.get(path, 0) + 1
    
    def get_familiarity(self, path: str) -> str:
        """Get familiarity level with a path"""
        count = self.path_exposures.get(path, 0)
        if count == 0:
            return "unknown"
        elif count <= 2:
            return "introduced"
        elif count <= 5:
            return "familiar"
        else:
            return "mastered"


@dataclass
class DomainProgress:
    """Progress within a specific domain"""
    domain_name: str
    tasks_completed: int = 0
    total_tasks: int = 0
    concepts_mastered: int = 0
    total_concepts: int = 0
    
    @property
    def completion_percentage(self) -> float:
        if self.total_tasks == 0:
            return 0.0
        return (self.tasks_completed / self.total_tasks) * 100


@dataclass
class TrainerState:
    """Complete trainer state with career tracking"""
    # Career path
    career_track: CareerTrack = CareerTrack.CLOUD_SECURITY
    current_phase: Phase = Phase.FOUNDATION
    
    # Progress tracking
    current_task_number: int = 0
    total_tasks_in_curriculum: int = 200
    completed_tasks: List[str] = field(default_factory=list)
    
    # Concept tracking
    concept_progress: Dict[str, ConceptProgress] = field(default_factory=dict)
    
    # Filesystem knowledge
    filesystem_knowledge: FilesystemKnowledge = field(default_factory=FilesystemKnowledge)
    
    # Domain progress
    domain_progress: Dict[str, DomainProgress] = field(default_factory=dict)
    
    # Session tracking
    session_start: str = ""
    total_time_spent_minutes: int = 0
    
    # Interview readiness
    ready_for_interviews: bool = False
    estimated_ready_date: str = ""
    
    def get_completion_percentage(self) -> float:
        """Overall curriculum completion"""
        if self.total_tasks_in_curriculum == 0:
            return 0.0
        return (self.current_task_number / self.total_tasks_in_curriculum) * 100
    
    def get_concepts_mastered(self) -> int:
        """Count of mastered concepts"""
        return sum(
            1 for cp in self.concept_progress.values() 
            if cp.mastery_level == MasteryLevel.MASTERED
        )
    
    def get_due_reviews(self) -> List[str]:
        """Get concepts due for review"""
        due = []
        for concept_id, progress in self.concept_progress.items():
            if (progress.next_review_task <= self.current_task_number 
                and progress.mastery_level != MasteryLevel.MASTERED
                and progress.exposures_completed < 6):
                due.append(concept_id)
        return due

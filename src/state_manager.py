"""
State management for Security Trainer
Handles JSON persistence with full state tracking
"""
import json
from pathlib import Path
from datetime import datetime
from models import (
    TrainerState, CareerTrack, Phase, MasteryLevel,
    ConceptProgress, FilesystemKnowledge, DomainProgress
)


class StateManager:
    """Manages persistent state for the trainer"""
    
    def __init__(self, state_file: Path):
        self.state_file = state_file
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
    
    def load(self) -> TrainerState:
        """Load state from disk or create new state"""
        if not self.state_file.exists():
            return self._create_initial_state()
        
        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return self._deserialize(data)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Could not load state ({e}), creating fresh state")
            return self._create_initial_state()
    
    def save(self, state: TrainerState):
        """Save state to disk"""
        data = self._serialize(state)
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    
    def _create_initial_state(self) -> TrainerState:
        """Create a fresh trainer state"""
        return TrainerState(
            session_start=datetime.now().isoformat()
        )
    
    def _serialize(self, state: TrainerState) -> dict:
        """Convert TrainerState to JSON-serializable dict"""
        return {
            "career_track": state.career_track.value,
            "current_phase": state.current_phase.value,
            "current_task_number": state.current_task_number,
            "total_tasks_in_curriculum": state.total_tasks_in_curriculum,
            "completed_tasks": state.completed_tasks,
            "concept_progress": {
                concept_id: {
                    "concept_id": cp.concept_id,
                    "exposures_completed": cp.exposures_completed,
                    "total_exposures_planned": cp.total_exposures_planned,
                    "last_seen_task": cp.last_seen_task,
                    "last_seen_date": cp.last_seen_date,
                    "next_review_task": cp.next_review_task,
                    "mastery_level": cp.mastery_level.value,
                    "retention_score": cp.retention_score
                }
                for concept_id, cp in state.concept_progress.items()
            },
            "filesystem_knowledge": {
                "path_exposures": state.filesystem_knowledge.path_exposures
            },
            "domain_progress": {
                domain: {
                    "domain_name": dp.domain_name,
                    "tasks_completed": dp.tasks_completed,
                    "total_tasks": dp.total_tasks,
                    "concepts_mastered": dp.concepts_mastered,
                    "total_concepts": dp.total_concepts
                }
                for domain, dp in state.domain_progress.items()
            },
            "session_start": state.session_start,
            "total_time_spent_minutes": state.total_time_spent_minutes,
            "ready_for_interviews": state.ready_for_interviews,
            "estimated_ready_date": state.estimated_ready_date
        }
    
    def _deserialize(self, data: dict) -> TrainerState:
        """Convert dict to TrainerState"""
        # Concept progress
        concept_progress = {}
        for concept_id, cp_data in data.get("concept_progress", {}).items():
            concept_progress[concept_id] = ConceptProgress(
                concept_id=cp_data["concept_id"],
                exposures_completed=cp_data["exposures_completed"],
                total_exposures_planned=cp_data["total_exposures_planned"],
                last_seen_task=cp_data["last_seen_task"],
                last_seen_date=cp_data["last_seen_date"],
                next_review_task=cp_data["next_review_task"],
                mastery_level=MasteryLevel(cp_data["mastery_level"]),
                retention_score=cp_data["retention_score"]
            )
        
        # Filesystem knowledge
        fs_data = data.get("filesystem_knowledge", {})
        filesystem_knowledge = FilesystemKnowledge(
            path_exposures=fs_data.get("path_exposures", {})
        )
        
        # Domain progress
        domain_progress = {}
        for domain, dp_data in data.get("domain_progress", {}).items():
            domain_progress[domain] = DomainProgress(
                domain_name=dp_data["domain_name"],
                tasks_completed=dp_data["tasks_completed"],
                total_tasks=dp_data["total_tasks"],
                concepts_mastered=dp_data["concepts_mastered"],
                total_concepts=dp_data["total_concepts"]
            )
        
        return TrainerState(
            career_track=CareerTrack(data["career_track"]),
            current_phase=Phase(data["current_phase"]),
            current_task_number=data["current_task_number"],
            total_tasks_in_curriculum=data["total_tasks_in_curriculum"],
            completed_tasks=data["completed_tasks"],
            concept_progress=concept_progress,
            filesystem_knowledge=filesystem_knowledge,
            domain_progress=domain_progress,
            session_start=data.get("session_start", ""),
            total_time_spent_minutes=data.get("total_time_spent_minutes", 0),
            ready_for_interviews=data.get("ready_for_interviews", False),
            estimated_ready_date=data.get("estimated_ready_date", "")
        )

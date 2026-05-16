"""
Main Trainer Engine
Orchestrates curriculum, state, and learning experience
"""
from pathlib import Path
from typing import Optional
from datetime import datetime, timedelta
from models import (
    EnhancedTask, TrainerState, CareerTrack, Phase,
    ConceptProgress, DomainProgress, MasteryLevel
)
from state_manager import StateManager
from curriculum_engine import CurriculumEngine
from task_renderer import TaskRenderer


class SecurityTrainer:
    """Main trainer engine for career-focused learning"""
    
    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        
        # Initialize components
        self.state_manager = StateManager(
            base_dir / "data/state/trainer_state.json"
        )
        self.curriculum = CurriculumEngine(base_dir / "templates")
        self.renderer = TaskRenderer()
        
        # Load state and curriculum
        self.state = self.state_manager.load()
        self.curriculum.load_all()
        
        # Update total tasks
        self.state.total_tasks_in_curriculum = self.curriculum.get_total_tasks()
        
        # Setup output
        self.output_dir = base_dir / "generated_tasks"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def get_next_task(self) -> Optional[EnhancedTask]:
        """Get the next task in curriculum"""
        return self.curriculum.get_next_task(self.state)
    
    def start_task(self) -> Optional[EnhancedTask]:
        """Get next task and save it"""
        task = self.get_next_task()
        if not task:
            return None
        
        # Save task as markdown
        self._save_task(task)
        
        return task
    
    def complete_task(self, task: EnhancedTask, time_spent_minutes: int = 0):
        """Mark a task as completed and update progress"""
        # Update task tracking
        self.state.current_task_number = task.sequence_number
        self.state.completed_tasks.append(task.task_id)
        self.state.total_time_spent_minutes += time_spent_minutes
        
        # Update concept progress
        if task.concept_id not in self.state.concept_progress:
            self.state.concept_progress[task.concept_id] = ConceptProgress(
                concept_id=task.concept_id
            )
        
        concept = self.state.concept_progress[task.concept_id]
        concept.update_exposure(task.sequence_number)
        
        # Update filesystem knowledge
        for fs_path in task.filesystem_paths:
            self.state.filesystem_knowledge.expose_path(fs_path.path)
        
        # Update domain progress
        if task.domain not in self.state.domain_progress:
            self.state.domain_progress[task.domain] = DomainProgress(
                domain_name=task.domain,
                total_tasks=len(self.curriculum.get_tasks_by_domain(task.domain))
            )
        
        domain = self.state.domain_progress[task.domain]
        domain.tasks_completed += 1
        
        # Update phase if needed
        self._update_phase()
        
        # Update interview readiness
        self._update_interview_readiness()
        
        # Save state
        self.state_manager.save(self.state)
    
    def _update_phase(self):
        """Move to next phase if current phase complete"""
        current_phase_tasks = self.curriculum.get_tasks_by_phase(self.state.current_phase)
        completed_in_phase = sum(
            1 for task_id in self.state.completed_tasks
            if self.curriculum.get_task_by_id(task_id) 
            and self.curriculum.get_task_by_id(task_id).phase == self.state.current_phase
        )
        
        if completed_in_phase >= len(current_phase_tasks):
            # Move to next phase
            current_value = self.state.current_phase.value
            if current_value < 4:
                self.state.current_phase = Phase(current_value + 1)
                print(f"\n[Phase Complete] Moving to Phase {current_value + 1}\n")
    
    def _update_interview_readiness(self):
        """Update interview readiness assessment"""
        completion = self.state.get_completion_percentage()
        mastered = self.state.get_concepts_mastered()
        
        # Ready when 75% complete with good mastery
        if completion >= 75 and mastered >= 20:
            self.state.ready_for_interviews = True
        
        # Estimate ready date based on current pace
        if self.state.current_task_number > 0 and not self.state.ready_for_interviews:
            tasks_remaining = self.state.total_tasks_in_curriculum - self.state.current_task_number
            # Assume 5 tasks per day average
            days_remaining = tasks_remaining // 5
            ready_date = datetime.now() + timedelta(days=days_remaining)
            self.state.estimated_ready_date = ready_date.strftime("%Y-%m-%d")
    
    def get_progress_summary(self) -> dict:
        """Get comprehensive progress summary"""
        return {
            "career_track": self.state.career_track.value,
            "current_phase": self.state.current_phase.value,
            "phase_name": self._get_phase_name(self.state.current_phase),
            "current_task": self.state.current_task_number,
            "total_tasks": self.state.total_tasks_in_curriculum,
            "completion_percentage": self.state.get_completion_percentage(),
            "concepts_mastered": self.state.get_concepts_mastered(),
            "total_concepts": len(self.state.concept_progress),
            "ready_for_interviews": self.state.ready_for_interviews,
            "estimated_ready_date": self.state.estimated_ready_date,
            "time_spent_minutes": self.state.total_time_spent_minutes,
            "domain_progress": {
                name: {
                    "completed": dp.tasks_completed,
                    "total": dp.total_tasks,
                    "percentage": dp.completion_percentage
                }
                for name, dp in self.state.domain_progress.items()
            },
            "filesystem_paths_known": len(self.state.filesystem_knowledge.path_exposures)
        }
    
    def _get_phase_name(self, phase: Phase) -> str:
        """Get human-readable phase name"""
        names = {
            Phase.FOUNDATION: "Foundation - Linux Fundamentals",
            Phase.CORE_SECURITY: "Core Security Concepts",
            Phase.ADVANCED_SECURITY: "Advanced Security & Operations",
            Phase.INTEGRATION: "Integration & Mastery",
            Phase.HARDENING: "System Hardening & Compliance",
            Phase.AUTOMATION: "Automation & Scripting",
            Phase.INCIDENT_RESPONSE: "Incident Response & Forensics"
        }
        return names.get(phase, "Unknown")
    
    def _save_task(self, task: EnhancedTask):
        """Save task as markdown file"""
        filename = self.renderer.get_filename(task)
        filepath = self.output_dir / filename
        
        markdown = self.renderer.render(task, self.state)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown)
    
    def reset(self):
        """Reset trainer to initial state"""
        self.state = TrainerState(
            session_start=datetime.now().isoformat(),
            total_tasks_in_curriculum=self.curriculum.get_total_tasks()
        )
        self.state_manager.save(self.state)
        
        # Clean generated tasks
        for f in self.output_dir.glob("*.md"):
            f.unlink()
        
        print("Trainer reset to fresh state")

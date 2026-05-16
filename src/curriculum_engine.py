"""
Curriculum Engine
Manages sequential task progression and spaced repetition
"""
import json
from pathlib import Path
from typing import List, Dict, Optional
from models import (
    EnhancedTask, TrainerState, Phase, ExposureType,
    FilesystemPath, CareerRelevance, ConceptProgress, MasteryLevel
)


class CurriculumEngine:
    """Manages the structured curriculum and task progression"""
    
    def __init__(self, templates_dir: Path):
        self.templates_dir = templates_dir
        self._all_tasks: List[EnhancedTask] = []
        self._tasks_by_id: Dict[str, EnhancedTask] = {}
        self._loaded = False
    
    def load_all(self):
        """Load all curriculum tasks from disk"""
        if self._loaded:
            return
        
        self._all_tasks = []
        
        # Load tasks in phase order
        phase_dirs = sorted(self.templates_dir.iterdir())
        for phase_dir in phase_dirs:
            if phase_dir.is_dir():
                self._load_phase_directory(phase_dir)
        
        # Sort by sequence number to ensure proper order
        self._all_tasks.sort(key=lambda t: t.sequence_number)
        
        # Build lookup
        self._tasks_by_id = {task.task_id: task for task in self._all_tasks}
        
        self._loaded = True
        print(f"Loaded {len(self._all_tasks)} tasks across curriculum")
    
    def _load_phase_directory(self, phase_dir: Path):
        """Load all tasks from a phase directory"""
        for json_file in sorted(phase_dir.glob("*.json")):
            self._load_task_file(json_file)
    
    def _load_task_file(self, file_path: Path):
        """Load tasks from a JSON file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            tasks_data = data if isinstance(data, list) else [data]
            
            for task_data in tasks_data:
                task = self._parse_task(task_data)
                self._all_tasks.append(task)
                
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Warning: Could not load {file_path}: {e}")
    
    def _parse_task(self, data: dict) -> EnhancedTask:
        """Parse a task from dictionary"""
        # Parse filesystem paths
        fs_paths = []
        for fs_data in data.get("filesystem_paths", []):
            fs_paths.append(FilesystemPath(
                path=fs_data["path"],
                purpose=fs_data["purpose"],
                security_significance=fs_data.get("security_significance", ""),
                is_critical=fs_data.get("is_critical", False)
            ))
        
        # Parse career relevance
        cr_data = data.get("career_relevance", {})
        career_relevance = CareerRelevance(
            cloud_security=cr_data.get("cloud_security", ""),
            security_engineer=cr_data.get("security_engineer", ""),
            devsecops=cr_data.get("devsecops", "")
        )
        
        return EnhancedTask(
            task_id=data["task_id"],
            concept_id=data["concept_id"],
            phase=Phase(data["phase"]),
            domain=data["domain"],
            sequence_number=data["sequence_number"],
            title=data["title"],
            what=data["what"],
            why=data["why"],
            when=data["when"],
            core_principle=data["core_principle"],
            career_relevance=career_relevance,
            instruction=data["instruction"],
            command_hint=data.get("command_hint", ""),
            filesystem_paths=fs_paths,
            security_implications=data.get("security_implications", []),
            common_mistakes=data.get("common_mistakes", []),
            industry_standards=data.get("industry_standards", []),
            verification_command=data["verification_command"],
            expected_output=data["expected_output"],
            hints=data.get("hints", []),
            next_steps=data.get("next_steps", []),
            difficulty=data.get("difficulty", 1),
            time_goal_minutes=data.get("time_goal_minutes", 3),
            exposure_type=ExposureType(data.get("exposure_type", "first_exposure")),
            prerequisites=data.get("prerequisites", []),
            wsl_compatible=data.get("wsl_compatible", True),
            wsl_notes=data.get("wsl_notes", "")
        )
    
    def get_next_task(self, state: TrainerState) -> Optional[EnhancedTask]:
        """
        Get the next task based on curriculum and spaced repetition
        
        Priority order:
        1. Due reviews (spaced repetition)
        2. Next task in sequence (curriculum)
        """
        if not self._loaded:
            self.load_all()
        
        # Get next sequential task
        next_sequence = state.current_task_number + 1
        
        # Find the task with this sequence number
        for task in self._all_tasks:
            if task.sequence_number == next_sequence:
                return task
        
        # No more tasks
        return None
    
    def get_task_by_id(self, task_id: str) -> Optional[EnhancedTask]:
        """Get specific task by ID"""
        if not self._loaded:
            self.load_all()
        return self._tasks_by_id.get(task_id)
    
    def get_total_tasks(self) -> int:
        """Get total number of tasks in curriculum"""
        if not self._loaded:
            self.load_all()
        return len(self._all_tasks)
    
    def get_tasks_by_phase(self, phase: Phase) -> List[EnhancedTask]:
        """Get all tasks in a specific phase"""
        if not self._loaded:
            self.load_all()
        return [t for t in self._all_tasks if t.phase == phase]
    
    def get_tasks_by_domain(self, domain: str) -> List[EnhancedTask]:
        """Get all tasks in a specific domain"""
        if not self._loaded:
            self.load_all()
        return [t for t in self._all_tasks if t.domain == domain]
    
    def check_prerequisites_met(self, task: EnhancedTask, state: TrainerState) -> bool:
        """Check if prerequisites for a task have been completed"""
        for prereq_id in task.prerequisites:
            if prereq_id not in state.completed_tasks:
                return False
        return True

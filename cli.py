#!/usr/bin/env python3
"""
Linux Security Trainer - CLI Interface
Career-focused security training through Linux fundamentals
"""
import sys
import io
from pathlib import Path

# Ensure UTF-8 output on all platforms (fixes Windows cp1252 / charmap errors)
if hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# Make src/ importable
sys.path.insert(0, str(Path(__file__).parent / "src"))

from trainer import SecurityTrainer
from models import MasteryLevel


BANNER = """
================================================
  LINUX SECURITY TRAINER  -  Career Edition
  Cloud Security | Security Engineering | DevSecOps
================================================
"""

MENU = """
  [n] Next task          [p] Progress report
  [c] Complete task      [r] Review concepts due
  [s] Show current task  [j] Jump to task number
  [x] Reset progress     [q] Quit
"""


class TrainerCLI:
    def __init__(self):
        base_dir = Path(__file__).parent
        self.trainer = SecurityTrainer(base_dir)
        self.current_task = None

    def run(self):
        print(BANNER)
        self._show_quick_status()
        print(MENU)

        while True:
            try:
                choice = input("trainer> ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nKeep practicing. Goodbye.")
                break

            if choice in ("q", "quit", "exit"):
                print("Progress saved. Goodbye.")
                break
            elif choice in ("n", "next"):
                self._next_task()
            elif choice in ("s", "show"):
                self._show_current()
            elif choice in ("c", "complete"):
                self._complete_task()
            elif choice in ("p", "progress"):
                self._progress_report()
            elif choice in ("r", "review"):
                self._reviews_due()
            elif choice in ("j", "jump"):
                self._jump_to_task()
            elif choice in ("x", "reset"):
                self._reset()
            elif choice in ("h", "help", "?"):
                print(MENU)
            elif choice == "":
                continue
            else:
                print("Unknown command. Type 'h' for help.")

    # ----- actions -----

    def _show_quick_status(self):
        s = self.trainer.state
        pct = s.get_completion_percentage()
        print(f"  Career track : {s.career_track.value.replace('_', ' ').title()}")
        print(f"  Progress     : Task {s.current_task_number}/{s.total_tasks_in_curriculum} ({pct:.0f}%)")
        print(f"  Phase        : {self.trainer._get_phase_name(s.current_phase)}")
        print(f"  Concepts     : {s.get_concepts_mastered()} mastered")

    def _next_task(self):
        task = self.trainer.start_task()
        if not task:
            print("\n  No more tasks available. You've reached the end of the")
            print("  current curriculum content. More tasks are added over time.\n")
            return
        self.current_task = task
        self._render_task_summary(task)
        filename = self.trainer.renderer.get_filename(task)
        print(f"\n  Full task written to: generated_tasks/{filename}")
        print("  Open that file for the complete briefing.")
        print("  When done, type 'c' to mark it complete.\n")

    def _show_current(self):
        if not self.current_task:
            print("  No task loaded. Type 'n' for the next task.")
            return
        self._render_task_summary(self.current_task)

    def _render_task_summary(self, task):
        print()
        print("  " + "-" * 60)
        print(f"  TASK {task.sequence_number:03d}: {task.title}")
        print("  " + "-" * 60)
        print(f"  Domain     : {task.domain}")
        print(f"  Difficulty : {'*' * task.difficulty}  ({task.time_goal_minutes} min goal)")
        print(f"  Exposure   : {task.exposure_type.value.replace('_', ' ')}")
        print()
        print(f"  WHAT : {task.what}")
        print()
        print(f"  WHY  : {task.why[:200]}{'...' if len(task.why) > 200 else ''}")
        print()
        print(f"  TRY  : {task.command_hint}")
        print(f"  CHECK: {task.verification_command}")

    def _complete_task(self):
        if not self.current_task:
            print("  No task loaded. Type 'n' to get one first.")
            return
        raw = input("  Minutes spent (Enter to skip): ").strip()
        minutes = int(raw) if raw.isdigit() else 0
        task = self.current_task
        self.trainer.complete_task(task, minutes)
        print(f"\n  [DONE] Task {task.sequence_number:03d} complete: {task.title}")

        cp = self.trainer.state.concept_progress.get(task.concept_id)
        if cp:
            print(f"    Concept '{task.concept_id}': "
                  f"{cp.exposures_completed}/{cp.total_exposures_planned} exposures "
                  f"| {cp.mastery_level.value}")
        self.current_task = None
        print("  Type 'n' for the next task.\n")

    def _progress_report(self):
        summary = self.trainer.get_progress_summary()
        print()
        print("  " + "=" * 60)
        print("  PROGRESS REPORT")
        print("  " + "=" * 60)
        print(f"  Career track     : {summary['career_track'].replace('_', ' ').title()}")
        print(f"  Phase            : {summary['phase_name']}")
        print(f"  Curriculum       : {summary['current_task']}/{summary['total_tasks']} "
              f"({summary['completion_percentage']:.1f}%)")
        print(f"  Concepts mastered: {summary['concepts_mastered']}/{summary['total_concepts']}")
        print(f"  Time invested    : {summary['time_spent_minutes']} minutes")
        print(f"  Filesystem paths : {summary['filesystem_paths_known']} encountered")
        print(f"  Interview ready  : {'YES' if summary['ready_for_interviews'] else 'not yet'}")
        if summary['estimated_ready_date']:
            print(f"  Est. ready date  : {summary['estimated_ready_date']}")

        if summary['domain_progress']:
            print()
            print("  Domain breakdown:")
            for name, dp in summary['domain_progress'].items():
                bar_len = 20
                filled = int(bar_len * dp['percentage'] / 100)
                bar = "#" * filled + "-" * (bar_len - filled)
                print(f"    {name:28s} [{bar}] {dp['completed']}/{dp['total']}")
        print()

    def _reviews_due(self):
        due = self.trainer.state.get_due_reviews()
        if not due:
            print("  No concept reviews due right now. Keep moving forward with 'n'.")
            return
        print(f"\n  {len(due)} concept(s) due for spaced-repetition review:")
        for concept_id in due:
            cp = self.trainer.state.concept_progress[concept_id]
            print(f"    - {concept_id}: {cp.exposures_completed} exposures so far, "
                  f"{cp.mastery_level.value}")
        print("  The curriculum interleaves these reviews automatically.\n")

    def _jump_to_task(self):
        raw = input("  Jump to task number: ").strip()
        if not raw.isdigit():
            print("  Please enter a number.")
            return
        target = int(raw)
        total = self.trainer.curriculum.get_total_tasks()
        if target < 1 or target > total:
            print(f"  Out of range. Valid: 1-{total}.")
            return
        # set state so the next task served is `target`
        self.trainer.state.current_task_number = target - 1
        self.trainer.state_manager.save(self.trainer.state)
        print(f"  Pointer set. Type 'n' to load task {target}.")

    def _reset(self):
        confirm = input("  Reset ALL progress? Type 'yes' to confirm: ").strip().lower()
        if confirm == "yes":
            self.trainer.reset()
            self.current_task = None
            print("  Progress reset.")
        else:
            print("  Reset cancelled.")


def main():
    try:
        TrainerCLI().run()
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

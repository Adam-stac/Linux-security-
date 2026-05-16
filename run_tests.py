#!/usr/bin/env python3
"""
Test suite for Linux Security Trainer
Run: python3 run_tests.py
"""
import sys
import json
import tempfile
import shutil
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from models import (
    TrainerState, CareerTrack, Phase, ExposureType, MasteryLevel,
    ConceptProgress, FilesystemKnowledge
)
from state_manager import StateManager
from curriculum_engine import CurriculumEngine
from trainer import SecurityTrainer
from task_renderer import TaskRenderer


PASS = 0
FAIL = 0


def check(name, condition, detail=""):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"  PASS  {name}")
    else:
        FAIL += 1
        print(f"  FAIL  {name}" + (f"  -> {detail}" if detail else ""))


BASE = Path(__file__).parent


def test_templates_valid_json():
    print("\n[1] Template JSON validity")
    template_dir = BASE / "templates"
    files = list(template_dir.rglob("*.json"))
    check("template files exist", len(files) > 0, f"found {len(files)}")
    for f in files:
        try:
            with open(f, encoding='utf-8') as fh:
                data = json.load(fh)
            check(f"{f.name} parses", isinstance(data, list) and len(data) > 0)
        except Exception as e:
            check(f"{f.name} parses", False, str(e))


def test_curriculum_loads():
    print("\n[2] Curriculum engine")
    ce = CurriculumEngine(BASE / "templates")
    ce.load_all()
    total = ce.get_total_tasks()
    check("curriculum loads tasks", total > 0, f"loaded {total}")

    tasks = ce._all_tasks
    seqs = [t.sequence_number for t in tasks]
    check("sequence numbers unique", len(seqs) == len(set(seqs)))
    check("sequence numbers contiguous from 1",
          sorted(seqs) == list(range(1, total + 1)),
          f"range {min(seqs)}-{max(seqs)}")

    # required fields populated
    sample = tasks[0]
    check("task has educational content",
          all([sample.what, sample.why, sample.when, sample.core_principle]))
    check("task has career relevance",
          all([sample.career_relevance.cloud_security,
               sample.career_relevance.security_engineer,
               sample.career_relevance.devsecops]))
    check("task has verification", bool(sample.verification_command))


def test_curriculum_sequential():
    print("\n[3] Sequential task selection")
    ce = CurriculumEngine(BASE / "templates")
    ce.load_all()
    state = TrainerState()

    first = ce.get_next_task(state)
    check("first task is sequence 1", first.sequence_number == 1)

    state.current_task_number = 1
    second = ce.get_next_task(state)
    check("second task is sequence 2", second.sequence_number == 2)

    state.current_task_number = ce.get_total_tasks()
    beyond = ce.get_next_task(state)
    check("returns None past end", beyond is None)


def test_state_persistence():
    print("\n[4] State persistence")
    tmpdir = Path(tempfile.mkdtemp())
    try:
        state_file = tmpdir / "state.json"
        sm = StateManager(state_file)

        state = sm.load()
        check("fresh state created", state.current_task_number == 0)

        state.current_task_number = 7
        state.completed_tasks = ["foundation_001", "foundation_002"]
        cp = ConceptProgress(concept_id="filesystem_navigation")
        cp.update_exposure(5)
        state.concept_progress["filesystem_navigation"] = cp
        state.filesystem_knowledge.expose_path("/etc")
        sm.save(state)

        check("state file written", state_file.exists())

        reloaded = sm.load()
        check("task number persists", reloaded.current_task_number == 7)
        check("completed tasks persist", len(reloaded.completed_tasks) == 2)
        check("concept progress persists",
              "filesystem_navigation" in reloaded.concept_progress)
        check("concept exposure count persists",
              reloaded.concept_progress["filesystem_navigation"].exposures_completed == 1)
        check("filesystem knowledge persists",
              reloaded.filesystem_knowledge.path_exposures.get("/etc") == 1)
    finally:
        shutil.rmtree(tmpdir)


def test_concept_progress_mastery():
    print("\n[5] Concept progress & spaced repetition")
    cp = ConceptProgress(concept_id="test_concept")
    check("starts at LEARNING", cp.mastery_level == MasteryLevel.LEARNING)

    cp.update_exposure(1)
    cp.update_exposure(2)
    check("PRACTICING after 2 exposures", cp.mastery_level == MasteryLevel.PRACTICING)

    cp.update_exposure(10)
    cp.update_exposure(20)
    check("REVIEWING after 4 exposures", cp.mastery_level == MasteryLevel.REVIEWING)

    cp.update_exposure(40)
    cp.update_exposure(80)
    check("MASTERED after 6 exposures", cp.mastery_level == MasteryLevel.MASTERED)
    check("next review scheduled forward", cp.next_review_task >= 80)


def test_filesystem_knowledge():
    print("\n[6] Filesystem knowledge tracking")
    fk = FilesystemKnowledge()
    check("unknown path", fk.get_familiarity("/etc") == "unknown")
    fk.expose_path("/etc")
    check("introduced after 1", fk.get_familiarity("/etc") == "introduced")
    for _ in range(4):
        fk.expose_path("/etc")
    check("familiar after 5", fk.get_familiarity("/etc") == "familiar")
    for _ in range(5):
        fk.expose_path("/etc")
    check("mastered after 10", fk.get_familiarity("/etc") == "mastered")


def test_trainer_end_to_end():
    print("\n[7] Trainer end-to-end flow")
    tmpdir = Path(tempfile.mkdtemp())
    try:
        # build an isolated copy so we don't touch real state
        work = tmpdir / "trainer"
        shutil.copytree(BASE / "templates", work / "templates")
        (work / "src").mkdir(parents=True)
        for py in (BASE / "src").glob("*.py"):
            shutil.copy(py, work / "src")
        shutil.copy(BASE / "cli.py", work / "cli.py")

        trainer = SecurityTrainer(work)
        check("trainer initializes", trainer is not None)
        check("curriculum total set",
              trainer.state.total_tasks_in_curriculum == trainer.curriculum.get_total_tasks())

        task = trainer.start_task()
        check("start_task returns task 1", task.sequence_number == 1)

        gen_files = list((work / "generated_tasks").glob("*.md"))
        check("task markdown generated", len(gen_files) == 1)

        # markdown contains the key educational sections
        md = gen_files[0].read_text()
        check("markdown has What section", "## 🎯 What" in md)
        check("markdown has Why section", "## 💡 Why" in md)
        check("markdown has career relevance", "Cloud Security Engineer" in md)

        trainer.complete_task(task, time_spent_minutes=5)
        check("completion advances pointer", trainer.state.current_task_number == 1)
        check("completed task recorded",
              task.task_id in trainer.state.completed_tasks)
        check("concept progress created",
              task.concept_id in trainer.state.concept_progress)
        check("time tracked", trainer.state.total_time_spent_minutes == 5)

        # next task should be 2
        task2 = trainer.start_task()
        check("next task is sequence 2", task2.sequence_number == 2)

        # state survives a reload
        trainer2 = SecurityTrainer(work)
        check("state reloaded from disk", trainer2.state.current_task_number == 1)
    finally:
        shutil.rmtree(tmpdir)


def test_renderer():
    print("\n[8] Task renderer")
    ce = CurriculumEngine(BASE / "templates")
    ce.load_all()
    task = ce._all_tasks[0]
    renderer = TaskRenderer()
    state = TrainerState()

    md = renderer.render(task, state)
    check("renders non-empty markdown", len(md) > 500)
    check("includes task title", task.title in md)
    check("includes verification command", task.verification_command in md)
    check("includes core principle", task.core_principle in md)

    filename = renderer.get_filename(task)
    check("filename well-formed",
          filename.startswith("task_001_") and filename.endswith(".md"),
          filename)


def test_career_coverage():
    print("\n[9] Content quality checks")
    ce = CurriculumEngine(BASE / "templates")
    ce.load_all()
    tasks = ce._all_tasks

    # every task has industry standards referenced
    with_standards = [t for t in tasks if t.industry_standards]
    check("all tasks cite industry standards",
          len(with_standards) == len(tasks),
          f"{len(with_standards)}/{len(tasks)}")

    # every task has filesystem context
    with_fs = [t for t in tasks if t.filesystem_paths]
    check("all tasks have filesystem context",
          len(with_fs) == len(tasks),
          f"{len(with_fs)}/{len(tasks)}")

    # every task has hints and common mistakes
    with_hints = [t for t in tasks if t.hints and t.common_mistakes]
    check("all tasks have hints + common mistakes",
          len(with_hints) == len(tasks),
          f"{len(with_hints)}/{len(tasks)}")

    # difficulty within range
    check("difficulty values in 1-5",
          all(1 <= t.difficulty <= 5 for t in tasks))

    # exposure types valid
    check("exposure types valid",
          all(isinstance(t.exposure_type, ExposureType) for t in tasks))

    # WSL compatibility documented
    wsl_documented = [t for t in tasks if t.wsl_notes]
    check("WSL notes present on all tasks",
          len(wsl_documented) == len(tasks),
          f"{len(wsl_documented)}/{len(tasks)}")


def main():
    print("=" * 64)
    print("  LINUX SECURITY TRAINER - TEST SUITE")
    print("=" * 64)

    test_templates_valid_json()
    test_curriculum_loads()
    test_curriculum_sequential()
    test_state_persistence()
    test_concept_progress_mastery()
    test_filesystem_knowledge()
    test_trainer_end_to_end()
    test_renderer()
    test_career_coverage()

    print("\n" + "=" * 64)
    print(f"  RESULTS: {PASS} passed, {FAIL} failed")
    print("=" * 64)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())

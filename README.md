# Linux Security Trainer — Career Edition

A hands-on Linux security trainer for people targeting roles in cloud security, security engineering, and DevSecOps. You learn by doing — real commands, real configs, real reasoning — not by watching videos or reading slides.

Tools come and go; concepts stay. This trainer drills the underlying principles — access control, least privilege, attack surface, auditing, identity lifecycle — using the Linux command line as the practice ground. Every task explains what to do, why it matters, when you'll use it, the core principle behind it, and how it maps to each career track.

**200 tasks. 7 phases. ~45 hours of structured practice. No account. No internet. No setup beyond Python 3.**

---

## Who this is for

- Career changers breaking into security with no prior Linux background
- Developers moving into DevSecOps or cloud security
- Works on Linux, macOS (with a Linux VM), or Windows via WSL2 — every task has WSL2 notes

---

## What you learn

| Phase | Domain | Tasks | Est. Time |
|-------|--------|-------|-----------|
| 1 | Foundation — filesystem, permissions, processes, logs | 40 | ~8h |
| 2 | Identity & Access Control — users, sudo, SSH, PAM, auditd | 40 | ~9h |
| 3 | Network Security — firewalls, tcpdump, hardening, forensics | 36 | ~8h |
| 4 | Data Protection & Cryptography — TLS, GPG, LUKS, secrets | 24 | ~6h |
| 5 | System Hardening & Compliance — CIS benchmarks, AppArmor, auditd | 30 | ~7h |
| 6 | Automation & Scripting — bash security scripts, monitoring, pipelines | 20 | ~5h |
| 7 | Incident Response & Forensics — PICERL, evidence collection, threat hunting | 10 | ~3h |

Each phase ends with a **capstone** — a structured security assessment you write up and keep as a portfolio piece.

---

## Requirements

- Python 3.8+
- A Linux environment — WSL2 on Windows works fully
- No third-party packages, no pip install, no internet required

---

## Quick start

```bash
# Linux / WSL2
cd security-trainer
python3 cli.py

# Windows PowerShell
cd security-trainer
python cli.py
```

| Key | Action |
|-----|--------|
| `n` | Load next task — writes full briefing to `generated_tasks/` |
| `c` | Mark task complete |
| `p` | Progress report |
| `r` | Show concepts due for spaced repetition review |
| `s` | Show current task again |
| `j` | Jump to a specific task number |
| `x` | Reset all progress |
| `q` | Quit — progress saves automatically |

---

## How it teaches

Every task answers five questions:

- **What** — what you are doing and what command or concept is involved
- **Why** — why it matters in real security work
- **When** — the specific job situations where you will use this
- **Core principle** — the underlying idea, not just the command
- **Career relevance** — how it applies across cloud security, security engineering, and DevSecOps

Concepts are revisited up to six times at widening intervals (spaced repetition). The curriculum is sequential — each task builds on the last. Stop any time; your progress is saved automatically.

---

## Why no dependencies

Extract the archive, run `python3 cli.py`, you are in. No pip, no npm, no Docker, no database — nothing to install, break, or maintain. The entire codebase uses only Python standard library. You can read every line of it. That matters when the tool is teaching you to audit systems and question what is running on them.

---

## Project layout

```
security-trainer/
├── cli.py                   # entry point — run this
├── run_tests.py             # test suite (71 checks)
├── src/                     # engine: curriculum, state, rendering
├── templates/               # task content — 7 phase directories
│   ├── 01_foundation/
│   ├── 02_identity_access/
│   ├── 03_network_security/
│   ├── 04_data_protection/
│   ├── 05_system_hardening/
│   ├── 06_automation/
│   └── 07_incident_response/
├── generated_tasks/         # per-task briefings written at runtime
├── data/state/              # your progress, saved automatically
└── docs/                    # learning guide and career path notes
```

---

## Running the tests

```bash
python3 run_tests.py
```

71 checks covering template validity, curriculum integrity, spaced repetition logic, state persistence, and end-to-end trainer flow.

---

## Adding tasks

Drop a JSON file into the relevant `templates/<phase>/` directory following the schema of any existing file. The curriculum engine picks it up automatically on next launch. Sequence numbers must stay contiguous.

---

## Roadmap

| Phase | Domain | Tasks | Status |
|-------|--------|-------|--------|
| 1 | Foundation | 40 | Complete |
| 2 | Identity & Access Control | 40 | Complete |
| 3 | Network Security | 36 | Complete |
| 4 | Data Protection & Cryptography | 24 | Complete |
| 5 | System Hardening & Compliance | 30 | Complete |
| 6 | Automation & Scripting | 20 | Complete |
| 7 | Incident Response & Forensics | 10 | Complete |

See `docs/LEARNING_GUIDE.md` and `docs/CAREER_PATHS.md` for more.

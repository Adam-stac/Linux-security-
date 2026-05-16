# Learning Guide

How to get the most out of the Linux Security Trainer.

## The mindset

You are not memorising commands. You are building **mental models** of how
Linux security works, then proving you can apply them. By the end you should
be able to walk into a room and explain *why* a system is or isn't secure —
and then fix it.

## A good daily session

A sustainable pace beats a heroic one. Aim for **3–5 tasks per session**,
4–5 sessions a week.

1. **Load a task** (`n`). Read the in-terminal summary.
2. **Open the full briefing** in `generated_tasks/`. Read all of it — the
   Why and Core Principle sections are the point, not filler.
3. **Actually run the commands** in your own terminal. Reading is not doing.
4. **Run the verification command.** Confirm you got the expected result.
5. **Read the Common Mistakes.** These are the things interviewers probe.
6. **Mark it complete** (`c`) and log your minutes — it helps the trainer
   estimate your readiness date.

## Don't skip the reviews

The curriculum deliberately re-introduces concepts you've already seen —
labelled `short_review`, `medium_review`, `long_review`, and `mastery`.
These are not padding. They exist because of the **forgetting curve**:
without spaced reinforcement, you lose most of what you learn within a week.
A concept is only marked *mastered* after six exposures spread across the
curriculum.

When you hit a review task for something you "already know", treat it as a
timed drill. If it's slow or shaky, that's exactly the signal the review was
designed to catch.

## How to study each section of a task

- **What** — the concrete action. Do it.
- **Why** — the security reasoning. Be able to say this out loud.
- **When** — the real-world triggers. Connect it to scenarios.
- **Core Principle** — the transferable idea. This is what survives when the
  tool changes.
- **Career Relevance** — how it shows up in cloud security / security
  engineering / DevSecOps. Read your target track's line carefully.
- **Filesystem Context** — the paths that matter and *why* they're sensitive.
- **Security Implications / Common Mistakes** — interview gold. Internalise.
- **Industry Standards** — CIS / NIST / PCI-DSS references. Knowing a
  control maps to a named benchmark is a senior signal.

## Working in WSL

Every task has a WSL Notes section. The methodology is identical to
production Linux; occasionally a service isn't running by default or a log
file is sparse. When a task needs a service (e.g. SSH for the key-auth
tasks), the notes tell you how to start it. Don't let a missing log stop you
— the *technique* is what transfers.

## Self-assessment checkpoints

- **After Task 40 (end of Phase 1):** You should be able to do a cold
  security profile of an unfamiliar Linux box — users, services, listening
  ports, SUID files, recent changes — and summarise the risk in plain
  language.
- **After Phase 2:** You should be able to audit identity and access end to
  end: who exists, who has privilege, how authentication is configured, and
  what SSH access is granted.

## If you get stuck

- Each task has a **Hints** section — use it after a genuine attempt.
- Re-read the **prerequisite** tasks listed in the briefing.
- The `r` command shows which concepts are due for review — a weak area
  often traces back to a concept that hasn't had enough exposures yet.

## Pacing toward a goal

Use `p` to see your estimated readiness date. It's based on your actual
completion pace. If the date is later than you'd like, the lever is
consistency — more sessions per week — not longer, more exhausting sessions.

# Career Paths

This trainer is built around three related but distinct security careers.
Every task's **Career Relevance** section addresses all three so you can see
how one Linux skill pays off differently depending on where you're headed.

## The shared foundation

All three roles sit on the same base: you cannot secure, automate, or
investigate a system you don't understand at the command line. That's why
Phase 1 is identical for everyone — filesystem, permissions, processes,
packages, logs, networking, text processing. There are no shortcuts past it.

---

## Track 1 — Cloud Security Engineer

**What the job is:** securing workloads, identities, and data in cloud
environments (AWS, Azure, GCP). Day to day: reviewing IAM, auditing exposed
services, hardening instance images, responding to misconfigurations.

**Why Linux first:** cloud instances *are* Linux. IAM is the `/etc/passwd`
and permission model at planetary scale. Security groups are firewall rules.
Hardened AMIs are hardened Linux boxes. The mental models transfer directly
— this trainer builds those models.

**Tasks that matter most for you:**
- Phase 1: permissions (5–7), find for auditing (15, 36), networking (27–29)
- Phase 2: SSH keys (45–46) — cloud access *is* key management; SSH
  hardening (49); identity audit (50)
- Later phases: data protection, system hardening, automation

---

## Track 2 — Security Engineer

**What the job is:** broad defensive security — hardening, detection,
incident response, building and auditing controls across an organisation's
systems.

**Why Linux first:** you'll spend a large share of your career inside
`/etc`, reading logs, auditing permissions and accounts, and hardening
services. The investigation patterns in this trainer (find + grep pipelines,
log analysis, process forensics) are the literal daily work.

**Tasks that matter most for you:**
- Phase 1: logs and auth log analysis (18–21), process forensics (26, 37),
  the Phase 1 assessment (40)
- Phase 2: the full identity lifecycle (41–48), PAM (47), SSH hardening (49)
- Later phases: incident response and forensics especially

---

## Track 3 — DevSecOps

**What the job is:** embedding security into build and deployment pipelines
— securing CI/CD, container images, service accounts, and automated
infrastructure.

**Why Linux first:** containers are Linux processes with namespaces.
Pipelines are shell scripts. Service accounts, deploy keys, and least
privilege in automation are all the Linux identity and permission model.
Get it right here and it generalises to Kubernetes, Docker, and CI systems.

**Tasks that matter most for you:**
- Phase 1: processes (10–12), redirection and pipes (32), environment
  variables (33), text processing (31)
- Phase 2: service accounts (41), SSH keys for automation (45–46)
- Later phases: automation and scripting especially

---

## Choosing a focus

The trainer's default track is **Cloud Security Engineer**, but you don't
have to choose rigidly. The honest truth: at the start of a career these
three overlap heavily, and the foundation work is the same. Pick the track
whose later-phase emphasis appeals most, read that line in each task's
Career Relevance section closely — and keep an eye on the other two, because
roles in practice blend them.

## Interview readiness

The trainer flags `ready_for_interviews` once you're ~75% through with solid
concept mastery. That's a heuristic, not a guarantee. What actually makes
you interview-ready:

- You can **explain why**, not just type commands.
- You can do a **cold system assessment** and summarise risk in plain
  language (that's literally Task 40).
- You know the **common mistakes** and can articulate them.
- You can connect a practical action to a **named standard** (CIS/NIST/PCI).

Practise saying answers out loud. Fluency under mild pressure is the
differentiator.

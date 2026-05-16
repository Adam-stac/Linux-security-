"""
Task Renderer
Generates rich, educational markdown output for each task
"""
from models import EnhancedTask, TrainerState, ExposureType


class TaskRenderer:
    """Renders tasks as comprehensive learning markdown"""
    
    def render(self, task: EnhancedTask, state: TrainerState) -> str:
        """Render a complete task as markdown"""
        
        # Build phase indicator
        phase_indicator = self._get_phase_indicator(task)
        exposure_indicator = self._get_exposure_indicator(task)
        
        md = f"""# Task {task.sequence_number:03d}: {task.title}

{phase_indicator} | {exposure_indicator} | **Difficulty:** {'⭐' * task.difficulty}

---

## 🎯 What (The Task)

{task.what}

**Command Hint:**
```bash
{task.command_hint}
```

---

## 💡 Why (The Purpose)

{task.why}

---

## 🌍 When (Real-World Context)

{task.when}

---

## 🔑 Core Principle

**{task.core_principle}**

---

## 💼 Importance in the Field

### Cloud Security Engineer:
{task.career_relevance.cloud_security}

### Security Engineer:
{task.career_relevance.security_engineer}

### DevSecOps:
{task.career_relevance.devsecops}

---

## 📁 Filesystem Context

{self._render_filesystem_paths(task)}

---

## 🛡️ Security Implications

{self._render_list(task.security_implications, "✓")}

---

## ⚠️ Common Mistakes to Avoid

{self._render_list(task.common_mistakes, "❌")}

---

## 📋 Industry Standards

{self._render_list(task.industry_standards, "📜")}

---

## 🎬 Your Instructions

{task.instruction}

---

## ✅ Verification

**Command to verify your work:**
```bash
{task.verification_command}
```

**Expected output:**
```
{task.expected_output}
```

---

## 💭 Hints (Use if Stuck)

{self._render_numbered_list(task.hints)}

---

## 🚀 Next Steps

After mastering this task, you'll learn:

{self._render_list(task.next_steps, "→")}

---

## ⏱️ Time Goal: {task.time_goal_minutes} minutes

{self._render_wsl_notes(task)}

---

**Domain:** {task.domain} | **Concept:** {task.concept_id} | **Phase:** {task.phase.value}/4
"""
        return md
    
    def _get_phase_indicator(self, task: EnhancedTask) -> str:
        """Get phase indicator string"""
        phase_names = {
            1: "Phase 1: Foundation",
            2: "Phase 2: Identity & Access Control",
            3: "Phase 3: Network Security",
            4: "Phase 4: Data Protection & Cryptography",
            5: "Phase 5: System Hardening & Compliance",
            6: "Phase 6: Automation & Scripting",
            7: "Phase 7: Incident Response & Forensics"
        }
        return phase_names.get(task.phase.value, f"Phase {task.phase.value}")
    
    def _get_exposure_indicator(self, task: EnhancedTask) -> str:
        """Get exposure type indicator"""
        indicators = {
            ExposureType.FIRST_EXPOSURE: "🆕 First Exposure",
            ExposureType.IMMEDIATE_VARIATION: "🔄 Variation",
            ExposureType.SHORT_REVIEW: "📝 Short Review",
            ExposureType.MEDIUM_REVIEW: "🔍 Medium Review",
            ExposureType.LONG_REVIEW: "🎓 Long Review",
            ExposureType.MASTERY: "🏆 Mastery Check"
        }
        return indicators.get(task.exposure_type, "Practice")
    
    def _render_filesystem_paths(self, task: EnhancedTask) -> str:
        """Render filesystem paths section"""
        if not task.filesystem_paths:
            return "*No specific filesystem context for this task.*"
        
        result = ""
        for fs in task.filesystem_paths:
            critical_marker = " 🔴 **CRITICAL**" if fs.is_critical else ""
            result += f"\n**`{fs.path}`**{critical_marker}\n"
            result += f"- **Purpose:** {fs.purpose}\n"
            if fs.security_significance:
                result += f"- **Security Significance:** {fs.security_significance}\n"
        
        return result
    
    def _render_list(self, items: list, marker: str) -> str:
        """Render a list with custom markers"""
        if not items:
            return "*None specified.*"
        return "\n".join(f"{marker} {item}" for item in items)
    
    def _render_numbered_list(self, items: list) -> str:
        """Render a numbered list"""
        if not items:
            return "*No hints available.*"
        return "\n".join(f"{i}. {item}" for i, item in enumerate(items, 1))
    
    def _render_wsl_notes(self, task: EnhancedTask) -> str:
        """Render WSL-specific notes if present"""
        if not task.wsl_notes:
            return ""
        return f"\n---\n\n## 🪟 WSL Notes\n\n{task.wsl_notes}\n"
    
    def get_filename(self, task: EnhancedTask) -> str:
        """Generate filename for task"""
        # Clean domain name for filename
        domain_slug = task.domain.lower().replace(" ", "_").replace("&", "and")
        return f"task_{task.sequence_number:03d}_{domain_slug}.md"

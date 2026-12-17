
from pathlib import Path
from functools import lru_cache

SKILLS_DIR = Path(__file__).resolve().parent / "skills"

@lru_cache(maxsize=32)
def load_skill(skill_name: str) -> str:
    """讀取指定的 Agent Skill。"""

    if not skill_name.isidentifier():
        raise ValueError("Invalid skill name")

    skill_path = SKILLS_DIR / skill_name / "SKILL.md"

    if not skill_path.is_file():
        raise FileNotFoundError(
            f"Skill not found: {skill_name}"
        )

    return skill_path.read_text(encoding="utf-8")


def list_skills() -> list[str]:
    """列出目前可使用的 Skills。"""

    return sorted(
        folder.name
        for folder in SKILLS_DIR.iterdir()
        if folder.is_dir()
        and (folder / "SKILL.md").is_file()
    )

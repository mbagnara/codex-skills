# Codex Skills

Personal, reusable Codex skills for AI engineering and notebook development.

## Included skills

| Skill | Purpose |
|---|---|
| `write-clear-notebook-code` | Create, refactor, document, and validate clear Python code in Jupyter notebooks. |
| `single-agent-core` | Design minimal, bounded Single Agent systems with explicit state, tools, stop conditions, and escalation. |
| `rag-application-core` | Design grounded, evaluable, framework-independent classic or hybrid RAG applications. |

## Repository layout

```text
codex-skills/
├── skills/                 # One self-contained directory per Codex skill
├── scripts/                # Shared maintenance and validation utilities
├── LICENSE
└── README.md
```

## Install a skill locally

Copy a skill into the global personal skills directory:

```bash
mkdir -p ~/.agents/skills
cp -R skills/rag-application-core ~/.agents/skills/
```

Restart or open a new Codex session after installation so the skill catalog is refreshed.

## Add another skill

1. Create `skills/<skill-name>/SKILL.md`.
2. Use lowercase letters, digits, and hyphens for the directory and frontmatter `name`.
3. Keep detailed guidance in `references/`, reusable code in `scripts/`, and output resources in `assets/`.
4. Run the repository validator:

```bash
python3 scripts/validate_skills.py
```

5. Commit the new or updated skill intentionally.

## Add shared scripts

Place repository-level utilities in `scripts/`. Keep skill-specific scripts inside the corresponding `skills/<skill-name>/scripts/` directory.

## Validation

The validator uses only the Python standard library. It checks each skill directory for a valid `SKILL.md`, matching names, non-empty descriptions, referenced local files, and common credential patterns.

## License

Released under the [MIT License](LICENSE).

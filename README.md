# RECETOX Agent Skills

Collection of agent skills developed at RECETOX. Skills are reusable
instructions that help an AI agent perform a specific task consistently.

## Skills

Skills live in `skills/`, with one directory per skill. Each skill directory
must contain a `SKILL.md` file:

```text
skills/
└── <skill-name>/
    ├── SKILL.md
    ├── scripts/       # optional
    ├── references/    # optional
    └── assets/        # optional
```

The `SKILL.md` file starts with YAML frontmatter containing a lowercase,
hyphenated `name` and a concise `description` of what the skill does and when
to use it. The rest of the file contains the instructions for the agent.
Keep instructions focused and self-contained; add supporting files only when
they are useful to the skill.

See [`skills/README.md`](skills/README.md) for authoring and contribution
guidance.

## Use a skill

Copy or link the skill directory into the skills location supported by your
agent. Consult that agent's documentation for the exact location and any
additional setup required.

# Creating a skill

Add each skill in its own directory under `skills/`, using a short,
lowercase, hyphenated directory name. For example:

```text
skills/
└── summarize-reports/
    ├── SKILL.md
    ├── references/    # optional supporting material
    ├── scripts/       # optional executable helpers
    └── assets/        # optional templates or other files
```

## `SKILL.md` format

Begin each `SKILL.md` with YAML frontmatter. The `name` should match its
directory name, and the `description` should explain the skill's purpose and
the situations in which an agent should use it.

```markdown
---
name: summarize-reports
description: Summarize research reports into concise, structured findings.
---

# Summarize reports

Explain the task and give the agent clear, actionable instructions.
Describe any required inputs, expected output, and important constraints.
```

Keep the instructions focused on the task. Avoid duplicating information that
belongs in supporting files; link to those files with paths relative to the
skill directory. Do not include secrets or sensitive data.

## Contributing

- Add or update the skill's `SKILL.md` and any supporting files in its
  directory.
- Keep each skill self-contained and include only files needed to use it.
- Update the skill's documentation when its behavior or requirements change.
- Check that links and referenced paths work from the skill directory.

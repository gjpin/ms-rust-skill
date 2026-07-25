# Skill evaluations

These fixtures are release evidence, not instructions loaded by the runtime skill.

## Trigger evaluation

For every prompt in `trigger-corpus.json`, use a new clean session three times with the skill installed and record whether it activates. A positive prompt passes at two or more activations; a negative prompt passes at zero or one activation. Do this before changing `SKILL.md`'s description, and retain the run records with the release evidence.

## Task evaluation

Run each case in `task-cases.json` in an isolated session. Record the guidance selected, the scoped result, and the validation actually performed. Compare three clean with-skill runs against three baseline runs without the skill. Evaluate whether the selected guides, validation choices, and resulting changes meet the observable expectations; do not use the evaluation files as runtime context.

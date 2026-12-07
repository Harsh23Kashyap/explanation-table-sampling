# validate

validate_extension.py shares no code with src/ or scripts/. Usage: `python validate/validate_extension.py <package dir> <run name> <output.json>`. It reloads adult.data, recomputes gains with its own solver, recomputes the ratio, interval and verdict, and checks that planted corruptions are rejected.

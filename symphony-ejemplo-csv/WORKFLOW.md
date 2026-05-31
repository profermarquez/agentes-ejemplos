---
tracker:
  kind: linear
  project_slug: "ejemplo-symphony-123abc"

workspace:
  root: ~/code/workspaces

hooks:
  after_create: |
    git clone https://github.com/profermarquez/agentes-ejemplos.git .

agent:
  max_concurrent_agents: 1
  max_turns: 20

codex:
  command: codex app-server
---

You are working on a coding task.

Issue:
{{ issue.identifier }}

Title:
{{ issue.title }}

Description:
{{ issue.description }}

Your task is to modify this repository.

Goal:
Create a Python file named `ejemplo3.py`.

The script must:

1. Generate a CSV file named `datos.csv` in the same folder.
2. The CSV must have the following columns:
   - nombre
   - edad
3. The CSV must include these rows:
   - Ana, 25
   - Luis, 30
   - Marta, 35
   - Carlos, 40
   - Sofia, 28
4. Read `datos.csv` using pandas.
5. Validate that the file exists.
6. Validate that the column `edad` exists.
7. Convert `edad` to numeric values.
8. Calculate the average age.
9. Print the average age.
10. Handle basic errors with try/except.

Expected result:

```text
El promedio de edad es: 31.60
```

Implementation rules:

- Use Python.
- Use pandas.
- Do not require external input.
- Do not use notebooks.
- Do not ask questions.
- Create or update only the necessary files.
- Keep the solution simple.

Validation:

After writing the code, run:

```bash
pip install -r requirements.txt
python ejemplo3.py
```

Proof of work:

In your final report, include:

1. Files created or modified.
2. The command used to test the script.
3. The terminal output.
4. Whether the test passed.
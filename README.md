# Back-End-Development-Songs

IBM Back-End Development Capstone — Songs Service

Flask REST API backed by MongoDB with health, count, song listing and CRUD endpoints.

## Environment Setup

- Repository created from the IBM Skills Network Songs project template.
- `bin/setup.sh` executed successfully in the PythonAnywhere development environment on December 28, 2026.
- Python version: **Python 3.9.21 (3.9.x)**.
- Virtual environment: **backend-songs-venv**.

```bash
bash bin/setup.sh
source ~/.virtualenvs/backend-songs-venv/bin/activate
python --version
```

Verified setup output:

```text
Python 3.9.21
Environment setup completed: backend-songs-venv
```

Configure `MONGODB_URI` to point to a MongoDB instance, then run `python -m flask --app app run`. The integration workflow uses a real MongoDB test container.

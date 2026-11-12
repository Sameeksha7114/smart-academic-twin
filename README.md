# Smart Academic Twin

A beginner-friendly academic and career planning project. The first milestone is a small FastAPI service; database APIs, the React dashboard, and agents are planned for later phases.

## Backend setup (Windows Command Prompt)

Install Python from python.org first if `py --version` does not work. Then open Command Prompt in this project folder and run:

```cmd
py -m venv --upgrade venv
venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/health`. Interactive API docs are at `/docs`.

Set your local MySQL credentials in `.env` before configuring MySQL models and APIs. Load `database/schema.sql` into MySQL when you reach the database phase. Never commit `.env` or put API keys in source files.

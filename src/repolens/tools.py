
from fastmcp import FastMCP
import tomllib
import os
import subprocess
import re
from pathlib import Path
mcp = FastMCP("RepoLens")

BASE_DIR = Path(__file__).resolve().parents[2]

REPO_DIR = (BASE_DIR / "sample_repo").resolve()

REPORTS_DIR = BASE_DIR / "reports"

IS_VERCEL = os.getenv("VERCEL") == "1"
IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".pytest_cache",
    ".ruff_cache",
    "dist",
    "build"
}

SENSITIVE_FILES = {
    ".env",
    "credentials.json",
    "secrets.json",
    "id_rsa",
    "id_ed25519"
}

MAX_FILE_SIZE = 100_000
MAX_RESULTS = 200

def run_git(folder: str, args: list):
    """Run predefined Git commands."""
    if IS_VERCEL:
        raise ValueError(
            "Git history and diff are unavailable in the cloud demo."
        )

    folder = validate_path(folder)

    if not os.path.isdir(folder):
        raise ValueError("Folder does not exist.")

    if not (REPO_DIR / ".git").is_dir():
        raise ValueError("Git repository is not available.")

    result = subprocess.run(
        [
            "git",
            "--no-pager",
            "--git-dir", str(REPO_DIR / ".git"),
            "--work-tree", str(REPO_DIR),
            *args
        ],
        cwd=REPO_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
        timeout=15,
        shell=False
    )

    return result.stdout

def validate_path(path: str):
    """Validate access to the authorized repository."""

    resolved = (BASE_DIR / path).resolve()

    if not resolved.is_relative_to(REPO_DIR):
        raise ValueError(
            "Access outside repository is denied."
        )

    relative = resolved.relative_to(REPO_DIR)

    for part in relative.parts:

        if part in IGNORED_DIRS:
            raise ValueError("Restricted directory.")

        if (
            part.lower() in SENSITIVE_FILES
            or part.lower().startswith(".env.")
            or part.lower().endswith((".pem", ".key", ".pfx"))
        ):
            raise ValueError("Sensitive file access denied.")

    return str(resolved)


def get_safe_files(folder: str):
    """Yield accessible files inside the repository."""

    folder = validate_path(folder)

    if not os.path.isdir(folder):
        raise ValueError("Folder does not exist.")

    for root, dirs, files in os.walk(
        folder, followlinks=False
    ):

        dirs[:] = [
            d for d in dirs
            if d not in IGNORED_DIRS
            and not Path(root, d).is_symlink()
        ]

        for file in files:

            path = Path(root) / file

            if path.is_symlink():
                continue

            try:
                safe_path = validate_path(str(path))

                if not os.path.isfile(safe_path):
                    continue

                yield safe_path

            except (ValueError, OSError):
                continue


@mcp.tool()
def get_project_structure(folder: str):
    """Return accessible files inside a repository."""

    try:
        results = []

        for path in get_safe_files(folder):

            relative = os.path.relpath(path, BASE_DIR)

            results.append(relative)

            if len(results) >= MAX_RESULTS:
                return {
                    "files": results,
                    "limit_reached": True
                }

        return {
            "files": results,
            "limit_reached": False
        }

    except Exception as e:
        return str(e)





@mcp.tool()
def read_file(file: str):
    """Read an accessible text file from the repository."""

    try:
        file = validate_path(file)

        if not os.path.isfile(file):
            return "File does not exist."

        if os.path.getsize(file) > MAX_FILE_SIZE:
            return "File exceeds the allowed size limit."

        with open(file, "r", encoding="utf-8") as f:
            return f.read(MAX_FILE_SIZE)

    except UnicodeDecodeError:
        return "Only UTF-8 text files are supported."

    except Exception as e:
        return str(e)


@mcp.tool()
def search_code(pattern: str, folder: str):
    """Search for a pattern inside Python files."""

    try:
        results = []

        if not pattern.strip():
            return "Search pattern cannot be empty."

        for path in get_safe_files(folder):

            if not path.endswith(".py"):
                continue

            if os.path.getsize(path) > MAX_FILE_SIZE:
                continue

            with open(path, "r", encoding="utf-8",
                      errors="replace") as f:

                for number, line in enumerate(f, start=1):

                    if pattern.lower() in line.lower():

                        results.append({
                            "file": os.path.relpath(path, BASE_DIR),
                            "line": number,
                            "content": line.strip()[:500]
                        })

                        if len(results) >= MAX_RESULTS:
                            return {
                                "matches": results,
                                "limit_reached": True
                            }

        return {
            "matches": results,
            "limit_reached": False
        }

    except Exception as e:
        return str(e)


@mcp.tool()
def find_todos(folder: str):
    """Find TODO, FIXME and HACK markers."""

    try:
        results = []
        markers = ["TODO", "FIXME", "HACK"]

        for path in get_safe_files(folder):

            if not path.endswith(".py"):
                continue

            if os.path.getsize(path) > MAX_FILE_SIZE:
                continue

            with open(path, "r", encoding="utf-8",
                      errors="replace") as f:

                for number, line in enumerate(f, start=1):

                    for marker in markers:

                        if marker in line:

                            results.append({
                                "file": os.path.relpath(path, BASE_DIR),
                                "line": number,
                                "type": marker,
                                "content": line.strip()[:500]
                            })

                            if len(results) >= MAX_RESULTS:
                                return {
                                    "tasks": results,
                                    "limit_reached": True
                                }

        return {
            "tasks": results,
            "limit_reached": False
        }

    except Exception as e:
        return str(e)


@mcp.tool()
def analyze_dependencies(folder: str):
    """Analyze declared project dependencies."""

    try:
        folder = validate_path(folder)

        if not os.path.isdir(folder):
            return "Folder does not exist."

        results = {}

        requirements = validate_path(
            os.path.join(folder, "requirements.txt")
        )

        pyproject = validate_path(
            os.path.join(folder, "pyproject.toml")
        )

        if os.path.isfile(requirements):

            if os.path.getsize(requirements) <= MAX_FILE_SIZE:

                with open(requirements, "r",
                          encoding="utf-8") as f:

                    results["requirements.txt"] = [
                        line.strip()
                        for line in f
                        if line.strip()
                        and not line.strip().startswith("#")
                    ]

            else:
                results["requirements.txt"] = "File too large."

        if os.path.isfile(pyproject):

            if os.path.getsize(pyproject) <= MAX_FILE_SIZE:

                with open(pyproject, "rb") as f:
                    data = tomllib.load(f)

                project = data.get("project", {})

                results["pyproject.toml"] = {
                    "name": project.get("name"),
                    "version": project.get("version"),
                    "python_version": project.get("requires-python"),
                    "dependencies": project.get("dependencies", []),
                    "optional_dependencies": project.get(
                        "optional-dependencies", {}
                    )
                }

            else:
                results["pyproject.toml"] = "File too large."

        return results

    except Exception as e:
        return str(e)



@mcp.tool()
def get_git_history(folder: str, limit: int = 5):
    """Return recent Git commits."""

    try:
        if not 1 <= limit <= 50:
            return "Limit must be between 1 and 50."

        output = run_git(folder, [
            "log",
            f"-{limit}",
            "--pretty=format:%h|%an|%ad|%s",
            "--date=short"
        ])

        results = []

        for line in output.splitlines():

            commit, author, date, message = line.split("|", 3)

            results.append({
                "commit": commit,
                "author": author,
                "date": date,
                "message": message[:500]
            })

        return results

    except subprocess.CalledProcessError as e:
        return e.stderr[:1000]

    except Exception as e:
        return str(e)
    
@mcp.tool()
def get_git_diff(folder: str, last_commit: bool = False):
    """Return uncommitted tracked file changes or
    changes introduced by the latest Git commit."""

    try:
        if not os.path.isdir(folder):
            return "Folder does not exist."

        if last_commit:
            command = [
                "git", "show", "--format=", "HEAD"
            ]
        else:
            command = [
                "git", "diff", "HEAD"
            ]

        result = subprocess.run(
            command,
            cwd=folder,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            timeout=15
        )

        if not result.stdout.strip():
            return "No changes found."

        return result.stdout

    except subprocess.CalledProcessError as e:
        return e.stderr

    except Exception as e:
        return str(e)


@mcp.tool()
def scan_code(folder: str):
    """Detect basic risky patterns in Python files."""

    try:
        results = []

        rules = {
            "eval(": ("Unsafe expression evaluation", "High"),
            "exec(": ("Dynamic code execution", "High"),
            "shell=True": ("Potential command injection", "High"),
            "password =": ("Possible hardcoded password", "High"),
            "api_key =": ("Possible hardcoded API key", "High"),
            "except:": ("Broad exception handling", "Medium"),
            "DEBUG = True": ("Debug mode enabled", "Low")
        }

        for path in get_safe_files(folder):

            if not path.endswith(".py"):
                continue

            if os.path.getsize(path) > MAX_FILE_SIZE:
                continue

            with open(path, "r", encoding="utf-8",
                      errors="replace") as f:

                for number, line in enumerate(f, start=1):

                    for pattern, details in rules.items():

                        if pattern in line:

                            results.append({
                                "file": os.path.relpath(path, BASE_DIR),
                                "line": number,
                                "issue": details[0],
                                "severity": details[1]
                            })

                            if len(results) >= MAX_RESULTS:
                                return {
                                    "total_issues": len(results),
                                    "issues": results,
                                    "limit_reached": True
                                }

        return {
            "total_issues": len(results),
            "issues": results,
            "limit_reached": False
        }

    except Exception as e:
        return str(e)


@mcp.tool()
def save_report(
    content: str,
    filename: str = "onboarding_report.md"
):
    """Save a generated Markdown onboarding report."""

    try:
        if not re.fullmatch(
            r"[a-zA-Z0-9_-]{1,80}\.md", filename
        ):
            return "Invalid Markdown filename."

        if not content.strip():
            return "Report cannot be empty."

        if len(content.encode("utf-8")) > MAX_FILE_SIZE:
            return "Report exceeds the allowed size limit."

        if IS_VERCEL:
            return {
                "status": "success",
                "message": "Report generated. Download or save it locally.",
                "filename": filename,
                "content": content
        }

        
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)

        if REPORTS_DIR.resolve() != REPORTS_DIR:
            return "Invalid reports directory."

        path = REPORTS_DIR / filename

        with open(path, "x", encoding="utf-8") as f:
            f.write(content)

        return {
            "status": "success",
            "message": "Report saved successfully.",
            "file": str(path)
        }

    except FileExistsError:
        return "Report already exists. Use another filename."

    except Exception as e:
        return str(e)
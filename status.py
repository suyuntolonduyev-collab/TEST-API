#!/usr/bin/env python
"""Статус проекта. Только читает файлы и git, ничего не меняет.

Запуск из корня проекта:
    .\\venv\\Scripts\\python.exe status.py
"""
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PY = ROOT / "venv" / "Scripts" / "python.exe"
FLASK = ROOT / "venv" / "Scripts" / "flask.exe"


def run(cmd, env=None):
    try:
        r = subprocess.run(
            cmd, cwd=ROOT, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=180, env=env,
        )
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, "", str(e)


def exists(path):
    return (ROOT / path).exists()


def file_has(path, text):
    p = ROOT / path
    if not p.is_file():
        return False
    return text in p.read_text(encoding="utf-8", errors="replace")


def git(*args):
    code, out, _ = run(["git", *args])
    return out if code == 0 else ""


def build_checks():
    """Список проверок: (название, выполнено, что сделать)."""
    checks = []

    def add(title, ok, hint=""):
        checks.append((title, bool(ok), hint))

    # --- Git ---
    add("Git-репозиторий", exists(".git"), "git init (или проверьте, что открыт нужный каталог)")
    porcelain = git("status", "--porcelain")
    add("Git: нет незакоммиченных изменений", porcelain == "",
        "Посмотрите git status, закоммитьте нужное или откатите лишнее")
    tracked = git("ls-files").splitlines()
    bad = [f for f in tracked
           if f.startswith(("venv/", "instance/")) or f == ".env" or f.endswith(".db")]
    add("Git: секреты и venv не в репозитории", not bad,
        "Убрать из индекса: git rm --cached " + " ".join(bad) if bad else "")

    # --- Окружение ---
    add("Виртуальное окружение venv", PY.exists(), "python -m venv venv")
    deps_ok = PY.exists() and run(
        [str(PY), "-c", "import flask, flask_login, flask_wtf, flask_migrate"])[0] == 0
    add("Зависимости установлены", deps_ok,
        ".\\venv\\Scripts\\python.exe -m pip install -r requirements.txt")
    add("Файл .env создан", exists(".env"), "Copy-Item .env.example .env")

    # --- База и миграции ---
    add("Папка миграций migrations/", exists("migrations/env.py"), "flask db init")
    if FLASK.exists():
        env = {**os.environ, "FLASK_APP": "run.py"}
        code, out, err = run([str(FLASK), "db", "current"], env=env)
        at_head = code == 0 and "(head)" in out + err
    else:
        at_head = False
    add("База на последней миграции (head)", at_head,
        ".\\venv\\Scripts\\flask.exe db upgrade")

    # --- Код каркаса ---
    add("app/__init__.py: db.create_all() удалён",
        not file_has("app/__init__.py", "create_all"),
        "Удалить блок with app.app_context(): db.create_all()")
    add("Защита от open redirect (is_safe_next)",
        file_has("app/auth/routes.py", "def is_safe_next"),
        "Заменить app/auth/routes.py целиком")

    # --- Инструменты разработки ---
    add("pytest.ini", exists("pytest.ini"), "Создать pytest.ini")
    add("requirements-dev.txt", exists("requirements-dev.txt"),
        "Создать requirements-dev.txt")
    pytest_installed = PY.exists() and run(
        [str(PY), "-m", "pytest", "--version"])[0] == 0
    add("pytest установлен", pytest_installed,
        ".\\venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt")
    add("AGENTS.md (правила для ИИ-агентов)", exists("AGENTS.md"), "Создать AGENTS.md")
    add("scripts/check.ps1", exists("scripts/check.ps1"), "Создать scripts/check.ps1")
    add("tests/conftest.py", exists("tests/conftest.py"), "Создать tests/conftest.py")
    tests_pass = pytest_installed and run(
        [str(PY), "-m", "pytest", "-q"])[0] == 0
    add("Тесты проходят (pytest -q)", tests_pass,
        "Написать первые тесты: tests/test_auth.py")

    # --- Этап 0 ---
    add("Роли пользователей (ROLE_STAFF в models.py)",
        file_has("app/models.py", "ROLE_STAFF"), "Этап 0: заменить класс User")
    add("Поля consent_personal_data_at и phone в models.py",
        file_has("app/models.py", "consent_personal_data_at"), "Этап 0: заменить класс User")
    add("Согласие в форме регистрации",
        file_has("app/auth/forms.py", "consent"), "Этап 0: forms.py, register.html")
    add("Декоратор staff_required (app/auth/permissions.py)",
        exists("app/auth/permissions.py"), "Этап 0: создать permissions.py")
    add("Команда set-role (app/cli.py)", exists("app/cli.py"), "Этап 0: создать cli.py")
    add("Страница /privacy", file_has("app/main/routes.py", "privacy"),
        "Этап 0: заглушка политики конфиденциальности")
    add("Flask-Babel подключён", file_has("app/extensions.py", "Babel"),
        "Следующий этап после 0: Flask-Babel")
    add("Модуль catalog", exists("app/catalog/__init__.py"),
        "Волна 1: модуль каталога")
    return checks


def main():
    print("=" * 60)
    print("СТАТУС ПРОЕКТА:", ROOT)
    print("=" * 60)

    print("\n-- Git --")
    print("Ветка:", git("rev-parse", "--abbrev-ref", "HEAD") or "не определена")
    print("Последние коммиты:")
    print(git("log", "--oneline", "-3") or "  (нет)")
    print("Незакоммиченные изменения:")
    print(git("status", "--short") or "  нет")

    checks = build_checks()

    print("\n-- Чек-лист --")
    for title, ok, _ in checks:
        print(f"[{'OK' if ok else '--'}] {title}")

    failed = [c for c in checks if not c[1]]
    print(f"\nВыполнено: {len(checks) - len(failed)} из {len(checks)}")

    print("\n-- Следующий шаг --")
    if failed:
        title, _, hint = failed[0]
        print(f"Проверка: {title}")
        print(f"Что сделать: {hint}")
    else:
        print("Все проверки пройдены.")


if __name__ == "__main__":
    main()
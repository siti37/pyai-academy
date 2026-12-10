"""Сквозной E2E-тест пути ученика против живого сервера http://127.0.0.1:8000."""

from __future__ import annotations

import httpx

BASE = "http://127.0.0.1:8000"


def test_spa_and_assets_served() -> None:
    r = httpx.get(f"{BASE}/", timeout=10)
    assert r.status_code == 200
    assert "Питон и ИИ" in r.text
    assert "/assets/app.js" in r.text
    assert "/assets/app.css" in r.text

    js = httpx.get(f"{BASE}/assets/app.js", timeout=10)
    css = httpx.get(f"{BASE}/assets/app.css", timeout=10)
    assert js.status_code == 200 and len(js.content) > 100_000
    assert css.status_code == 200 and ".topbar" in css.text


def test_course_structure_80_20_and_coverage() -> None:
    c = httpx.get(f"{BASE}/api/course", timeout=10).json()
    assert c["stats"]["modules"] == 11
    assert c["stats"]["lessons"] == 32
    assert c["stats"]["code_tasks"] == 68
    assert c["stats"]["quiz_tasks"] == 17
    assert c["stats"]["code_pct"] == 80.0
    assert c["stats"]["quiz_pct"] == 20.0

    for mod in c["modules"]:
        assert mod["stats"]["code_pct"] == 80.0
        assert mod["stats"]["quiz_pct"] == 20.0

    assert len(c["pdf_sources"]) == 2
    assert len(c["coverage_rows"]) == 45
    assert all(r["status"] == "Покрыто полностью" for r in c["coverage_rows"])


def test_student_journey_from_lesson1_to_capstone() -> None:
    # 1. Урок 1.1: открываем, проверяем скрытость hidden_tests, наличие Input/Output/sample_cases и подсказок
    l1 = httpx.get(f"{BASE}/api/lessons/m01_l01", timeout=10).json()
    task1 = l1["lesson"]["tasks"][0]
    assert task1["id"] == "m01_c1"
    assert "hidden_tests" not in task1
    assert len(task1["hints"]) == 3
    assert task1["output_description"] and len(task1["sample_cases"]) >= 3

    # 2. Запускаем первый теоретический пример с реальным stdin (input() / float(input()) / int(input()))
    ex0 = l1["lesson"]["examples"][0]
    ex_run = httpx.post(
        f"{BASE}/api/run",
        json={"code": ex0["code"], "stdin": ex0.get("stdin", "")},
        timeout=25,
    ).json()
    assert ex_run["ok"] is True
    assert ex_run["stdout"].strip() == ex0["expected_output"].strip()

    # 3. Неверная попытка со стартовым кодом -> понятная ошибка
    bad = httpx.post(
        f"{BASE}/api/check",
        json={"task_id": "m01_c1", "code": task1["starter_code"]},
        timeout=25,
    ).json()
    assert bad["passed"] is False
    assert bad["public_passed"] is False
    assert bad["diagnosis"]

    # 4. Запрос разбора решения и успешная проверка
    sol1 = httpx.get(f"{BASE}/api/solution/m01_c1", timeout=10).json()
    ok1 = httpx.post(
        f"{BASE}/api/check",
        json={"task_id": "m01_c1", "code": sol1["solution_code"]},
        timeout=25,
    ).json()
    assert ok1["passed"] is True and ok1["public_passed"] is True and ok1["hidden_passed"] is True

    # 5. Уроки 1.2 (списки/массивы/сортировка) и 1.3 (циклы/коллекции): наличие quiz с объяснением
    l2 = httpx.get(f"{BASE}/api/lessons/m01_l02", timeout=10).json()
    quiz2 = [t for t in l2["lesson"]["tasks"] if t["type"] == "quiz"][0]
    assert quiz2["id"] == "m01_q3" and quiz2["correct_index"] == 0 and len(quiz2["explanation"]) > 30
    l3 = httpx.get(f"{BASE}/api/lessons/m01_l03", timeout=10).json()
    quiz3 = [t for t in l3["lesson"]["tasks"] if t["type"] == "quiz"][0]
    assert quiz3["id"] == "m01_q1" and quiz3["correct_index"] == 1 and len(quiz3["explanation"]) > 30

    # 6. Итоговый проект (11.3): явная пометка учебного режима LLM и проверка этапа 4 (Ragas + DeepEval)
    cap = httpx.get(f"{BASE}/api/lessons/m11_l03", timeout=10).json()
    assert cap["lesson"]["edu_llm_mode"] is True
    sol_cap = httpx.get(f"{BASE}/api/solution/m11_c8", timeout=10).json()
    ok_cap = httpx.post(
        f"{BASE}/api/check",
        json={"task_id": "m11_c8", "code": sol_cap["solution_code"]},
        timeout=30,
    ).json()
    assert ok_cap["passed"] is True and ok_cap["public_passed"] is True and ok_cap["hidden_passed"] is True


def test_sandbox_handles_errors_cleanly() -> None:
    # Синтаксическая ошибка и исключение не роняют сервер
    err_res = httpx.post(f"{BASE}/api/run", json={"code": "print(1 / 0)"}, timeout=15).json()
    assert err_res["ok"] is False
    assert "ZeroDivisionError" in err_res["stderr"]
    assert err_res["diagnosis"]


def test_personal_account_postgresql_flow() -> None:
    import secrets
    from app import db

    # 1. Проверка подключения к PostgreSQL в /api/health
    h = httpx.get(f"{BASE}/api/health", timeout=10).json()
    assert h["db"]["connected"] is True and h["db"]["database"] == "pyai_academy"

    email = f"e2e_{secrets.token_hex(4)}@example.com"
    client = httpx.Client(base_url=BASE, timeout=25)
    try:
        # 2. Регистрация + перенос гостевого прогресса
        reg = client.post(
            "/api/auth/register",
            json={
                "email": email,
                "password": "secret123",
                "full_name": "Анна Тестовая",
                "goal_track": "Полный маршрут: Python -> ML -> LLM",
                "daily_goal_tasks": 5,
                "guest_state": {
                    "lastLessonId": "m01_l02",
                    "drafts": {"m01_c1": "# guest draft"},
                    "solvedTasks": {"m01_q1": True},
                    "quizAnswers": {"m01_q1": 1},
                    "hintsOpened": {"m01_c1": 1},
                    "attempts": [],
                },
            },
        )
        assert reg.status_code == 200, reg.text
        reg_data = reg.json()
        assert reg_data["authenticated"] is True
        assert reg_data["user"]["full_name"] == "Анна Тестовая"
        assert reg_data["state"]["drafts"]["m01_c1"] == "# guest draft"
        assert reg_data["state"]["solvedTasks"]["m01_q1"] is True

        # 3. Дубликат email возвращает 409
        dup = client.post(
            "/api/auth/register",
            json={"email": email, "password": "secret123", "full_name": "Дубль"},
        )
        assert dup.status_code == 409

        # 4. Обновление профиля и смена пароля в PostgreSQL
        upd = client.patch(
            "/api/account/profile",
            json={
                "full_name": "Анна Смирнова",
                "username": "anna_ai",
                "bio": "Учу Python и RAG",
                "goal_track": "Машинное обучение и PyTorch",
                "daily_goal_tasks": 4,
            },
        )
        assert upd.status_code == 200 and upd.json()["user"]["username"] == "anna_ai"

        pw = client.post(
            "/api/account/password",
            json={"current_password": "secret123", "new_password": "newpass456"},
        )
        assert pw.status_code == 200

        # 5. Синхронизация черновика, последнего урока, quiz и проверки задачи в PostgreSQL
        assert client.put("/api/account/last-lesson", json={"lesson_id": "m01_l01"}).status_code == 200
        sol1 = client.get("/api/solution/m01_c1").json()
        chk = client.post("/api/check", json={"task_id": "m01_c1", "code": sol1["solution_code"]})
        assert chk.status_code == 200 and chk.json()["passed"] is True

        # 5.5. Проверка шифрования на уровне сырых строк в PostgreSQL (нет открытого текста!)
        with db.get_pool().connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT email_enc, full_name_enc, username_enc, bio_enc FROM users WHERE id = %s",
                    (reg_data["user"]["id"],),
                )
                raw_user = cur.fetchone()
                assert raw_user["email_enc"].startswith("enc:v1:")
                assert email not in raw_user["email_enc"]
                assert raw_user["full_name_enc"].startswith("enc:v1:")
                assert "Анна" not in raw_user["full_name_enc"]
                assert raw_user["bio_enc"].startswith("enc:v1:")
                assert "RAG" not in raw_user["bio_enc"]

                cur.execute(
                    "SELECT code_enc FROM task_drafts WHERE user_id = %s AND task_id = 'm01_c1'",
                    (reg_data["user"]["id"],),
                )
                raw_draft = cur.fetchone()
                assert raw_draft["code_enc"].startswith("enc:v1:")
                assert "calc_final_price" not in raw_draft["code_enc"]

        # 6. Выход и повторный вход с новым паролем -> всё загружается из PostgreSQL!
        assert client.post("/api/auth/logout").status_code == 200
        assert client.get("/api/auth/me").json()["authenticated"] is False

        login = client.post("/api/auth/login", json={"email": email, "password": "newpass456"})
        assert login.status_code == 200
        me = client.get("/api/auth/me").json()
        assert me["authenticated"] is True
        assert me["user"]["full_name"] == "Анна Смирнова"
        assert me["state"]["lastLessonId"] == "m01_l01"
        assert me["state"]["solvedTasks"]["m01_c1"] is True
        assert me["analytics"]["solved_code"] >= 1
        assert me["analytics"]["solved_quiz"] >= 1
    finally:
        client.close()
        # Очищаем тестового пользователя из БД по слепому индексу email_hash
        from app.crypto import blind_index
        with db.get_pool().connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM users WHERE email_hash = %s", (blind_index(email),))
            conn.commit()


import json
import subprocess
import sys
from .models import CheckSolutionResponse, TaskPayload, TestResult


HARNESS_TEMPLATE = """
import json
import sys

USER_CODE = {user_code!r}
FUNC_NAME = {func_name!r}
TESTS = {tests_json!r}

namespace = {{}}
try:
    exec(USER_CODE, namespace)
except Exception as exc:
    print(json.dumps({{"fatal_error": f"Ошибка компиляции/выполнения кода: {{type(exc).__name__}}: {{exc}}"}}))
    sys.exit(0)

fn = namespace.get(FUNC_NAME)
if not callable(fn):
    print(json.dumps({{"fatal_error": f"Не найдена вызываемая функция `{{FUNC_NAME}}`"}}))
    sys.exit(0)

results = []
for t in TESTS:
    tid = t["id"]
    name = t["name"]
    inp = t["input_value"]
    exp = t["expected_output"]
    try:
        actual_val = fn(inp)
        if isinstance(exp, str) and exp.startswith("raise:"):
            expected_exc = exp.split(":", 1)[1]
            results.append({{
                "test_id": tid,
                "name": name,
                "passed": False,
                "status": f"Ожидалось исключение {{expected_exc}}, но функция вернула {{actual_val!r}}",
                "actual": repr(actual_val),
                "expected": expected_exc,
            }})
        else:
            ok = (actual_val == exp) and (type(actual_val) is type(exp))
            results.append({{
                "test_id": tid,
                "name": name,
                "passed": ok,
                "status": "Пройден" if ok else f"Неверный результат: получено {{actual_val!r}}",
                "actual": repr(actual_val),
                "expected": repr(exp),
            }})
    except Exception as exc:
        exc_name = type(exc).__name__
        if isinstance(exp, str) and exp.startswith("raise:"):
            expected_exc = exp.split(":", 1)[1]
            ok = (exc_name == expected_exc)
            results.append({{
                "test_id": tid,
                "name": name,
                "passed": ok,
                "status": "Пройден (исключение перехвачено)" if ok else f"Неверный тип исключения: {{exc_name}}",
                "actual": exc_name,
                "expected": expected_exc,
            }})
        else:
            results.append({{
                "test_id": tid,
                "name": name,
                "passed": False,
                "status": f"Неперехваченное исключение {{exc_name}}: {{exc}}",
                "actual": exc_name,
                "expected": repr(exp),
            }})

print(json.dumps({{"results": results}}))
"""


def run_solution_checks(task: TaskPayload, code: str) -> CheckSolutionResponse:
    """Запускает код студента в отдельном процессе с ограничением по времени."""
    tests_payload = [t.model_dump() for t in task.tests]
    script = HARNESS_TEMPLATE.format(
        user_code=code,
        func_name=task.function_name,
        tests_json=json.dumps(tests_payload, ensure_ascii=False),
    )

    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", script],
            capture_output=True,
            text=True,
            timeout=2.0,
        )
    except subprocess.TimeoutExpired:
        failed_results = [
            TestResult(
                test_id=t.id,
                name=t.name,
                passed=False,
                status="Превышен лимит времени выполнения (TimeoutExpired)",
                actual="TimeoutExpired",
                expected=str(t.expected_output),
            )
            for t in task.tests
        ]
        return CheckSolutionResponse(
            task_id=task.task_id,
            passed_count=0,
            total_count=len(task.tests),
            all_passed=False,
            results=failed_results,
            hint="Программа выполнялась дольше 2 секунд. Проверьте отсутствие бесконечных циклов или некорректной рекурсии.",
        )

    raw_out = (proc.stdout or "").strip().splitlines()
    parsed = {}
    if raw_out:
        try:
            parsed = json.loads(raw_out[-1])
        except json.JSONDecodeError:
            parsed = {"fatal_error": proc.stderr.strip() or "Ошибка вывода раннера"}

    if "fatal_error" in parsed:
        err_msg = parsed["fatal_error"]
        res_list = [
            TestResult(
                test_id=t.id,
                name=t.name,
                passed=False,
                status=err_msg,
                actual=err_msg,
                expected=str(t.expected_output),
            )
            for t in task.tests
        ]
        return CheckSolutionResponse(
            task_id=task.task_id,
            passed_count=0,
            total_count=len(task.tests),
            all_passed=False,
            results=res_list,
            hint="Проверьте синтаксис, отступы и точное имя требуемой функции в условии задания.",
        )

    test_results = [TestResult(**item) for item in parsed.get("results", [])]
    passed_cnt = sum(1 for r in test_results if r.passed)
    total_cnt = len(test_results)
    all_ok = (passed_cnt == total_cnt) and total_cnt > 0

    if all_ok:
        hint = "Все контрольные и краевые тесты успешно пройдены."
    else:
        failed = [r for r in test_results if not r.passed]
        first_fail = failed[0]
        if "ZeroDivisionError" in first_fail.status:
            hint = "Проверьте деление на длину коллекции (len(...)): при пустом списке или словаре обработайте этот случай отдельно."
        elif "TypeError" in first_fail.status:
            hint = "Проверьте валидацию типа входного аргумента (например, через isinstance(...)) и возбуждение исключения TypeError."
        else:
            hint = f"Обратите внимание на тест «{first_fail.name}»: сверьте краевые условия и тип возвращаемого значения."

    return CheckSolutionResponse(
        task_id=task.task_id,
        passed_count=passed_cnt,
        total_count=total_cnt,
        all_passed=all_ok,
        results=test_results,
        hint=hint,
    )
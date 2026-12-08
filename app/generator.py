from .models import GenerateTaskRequest, TaskPayload, TestCase


def generate_task(req: GenerateTaskRequest) -> TaskPayload:
    """Генерирует учебное задание по Python и набор контрольных/краевых тестов.

    В MVP используется детерминированный шаблонизатор с вариативностью по варианту
    и теме, который легко заменить на вызов LLM/DL-модели с валидацией схемы.
    """
    if req.topic == "dicts_exceptions":
        func_name = f"calc_avg_score_v{req.variant_index}"
        scale = 100 + (req.variant_index - 1) * 10
        statement = (
            f"Реализуйте функцию `{func_name}(grades: dict) -> float`, которая вычисляет "
            f"среднее арифметическое числовых значений словаря (например, баллов студентов по шкале до {scale}), "
            f"округленное до 2 знаков после запятой.\n"
            f"Краевые случаи и исключения:\n"
            f"1) Если `grades` — пустой словарь `{{}}`, вернуть `0.0`.\n"
            f"2) Если передан объект не типа `dict`, возбудить исключение `TypeError`."
        )
        starter_code = (
            f"def {func_name}(grades):\n"
            f"    # Напишите ваше решение здесь\n"
            f"    pass\n"
        )
        tests = [
            TestCase(
                id=1,
                name="Базовый словарь оценок",
                kind="basic",
                input_value={"Иванов": 80, "Петров": 90, "Сидорова": 100},
                expected_output=90.0,
            ),
            TestCase(
                id=2,
                name="Краевой случай: пустой словарь",
                kind="edge",
                input_value={},
                expected_output=0.0,
            ),
            TestCase(
                id=3,
                name="Исключение: передан список вместо словаря",
                kind="exception",
                input_value=[80, 90, 100],
                expected_output="raise:TypeError",
            ),
        ]
        return TaskPayload(
            task_id=f"dicts-{req.variant_index}",
            topic="Словари и обработка исключений",
            difficulty=req.difficulty,
            title=f"Вариант №{req.variant_index}. Среднее значение в словаре с проверкой типов",
            function_name=func_name,
            statement=statement,
            starter_code=starter_code,
            tests=tests,
        )

    func_name = f"filter_even_sorted_v{req.variant_index}"
    statement = (
        f"Реализуйте функцию `{func_name}(items: list) -> list`, которая отбирает четные целые числа "
        f"из списка и возвращает их в порядке возрастания.\n"
        f"Краевые случаи и исключения:\n"
        f"1) Если список пустой или четных чисел нет, вернуть пустой список `[]`.\n"
        f"2) Если `items` не является `list`, возбудить `TypeError`."
    )
    starter_code = (
        f"def {func_name}(items):\n"
        f"    # Напишите ваше решение здесь\n"
        f"    pass\n"
    )
    tests = [
        TestCase(
            id=1,
            name="Базовый список чисел",
            kind="basic",
            input_value=[7, 2, 9, 4, 2, 11],
            expected_output=[2, 2, 4],
        ),
        TestCase(
            id=2,
            name="Краевой случай: пустой список",
            kind="edge",
            input_value=[],
            expected_output=[],
        ),
        TestCase(
            id=3,
            name="Исключение: передан словарь вместо списка",
            kind="exception",
            input_value={"a": 2},
            expected_output="raise:TypeError",
        ),
    ]
    return TaskPayload(
        task_id=f"lists-{req.variant_index}",
        topic="Списки и функции",
        difficulty=req.difficulty,
        title=f"Вариант №{req.variant_index}. Фильтрация и сортировка списков",
        function_name=func_name,
        statement=statement,
        starter_code=starter_code,
        tests=tests,
    )
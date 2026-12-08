# АС-ГП-Python (MVP)

Прототип системы автоматической генерации и проверки учебных заданий по языку программирования Python с поддержкой краевых случаев (пустые структуры, неверные типы, исключения) и веб-интерфейсом.

## Запуск локально

```bash
python -m venv .venv
source .venv/bin/activate  # для Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
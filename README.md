# Лабораторная работа по Python. Вариант 1 - "Последняя коробка". 25КНТ-1 - Куракин Андрей
Сервис REST API на базе FastAPI для резервирования товаров, отмены резервов и проверки остатка находящихся в наличии товаров.

## Установка
1. Клонируйте репозиторий и перейдите в папку проекта
```powershell
git clone https://github.com/Prophet-141/Python-Lab-No.1
cd Python-Lab-No.1
```
2. Создайте, а затем активируйте виртуальное окружение (необходим Python 3.12)
* На Windows в PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
* На Linux:
```powershell
python -m venv .venv
source .venv/bin/activate
```


3. Установите зависимости
```powershell
pip install -r requirements-dev.txt
```
## Запуск сервиса
Сервис запускается данной командой:
```powershell
python -m uvicorn app:app --reload
```
После этого его можно открыть по адресу ``` http://127.0.0.1:8000 ```.
Также после запуска сервиса можно перейти по адресу ``` http://127.0.0.1:8000/docs ```, где Вам будет доступен веб-интерфейс на базе Swagger UI. С его помощью можно проще отправлять все тестовые запросы из браузера, без необходимости использования терминала.

Изначально сервис подгружает начальные данные из ``` examples/config.json ```, однако можно передать путь к альтернативному файлу конфигурации через переменную окружения ``` APP_CONFIG ``` одной из следующих команд (необходим JSON-файл с содержимым формата ``` {"stock": {"A": 10, "B": 15}} ```):
* Windows (PowerShell)
```powershell
%env:APP_CONFIG="path/to/custom_config.json"
```
* Linux (Bash)
```bash
export APP_CCONFIG=path/to/custom_config.json
```
## Запуск тестов и линтера
Запускайте из корня:
```powershell
python -m pytest -q
ruff check .
```
## Примеры запросов через ``` curl ```
Здесь приведены запросы, работающие на PowerShell v5.1
1. Проверка начального состояния:
```powershell
curl.exe -s http://127.0.0.1:8000/state
```

2. Резервирование 5 (т.е. всех доступных) единиц товара ``` A ``` под ID ``` r1 ```:
```powershell
curl.exe --% -s -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d "{\"id\":\"r1\",\"sku\":\"A\",\"quantity\":5}"
```

3. Попытка резервирования ещё 1 единицы товара при отсутствии остатка под ID ``` r2 ```:
```powershell
curl.exe --% -s -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d "{\"id\":\"r2\",\"sku\":\"A\",\"quantity\":1}"
```

4. Проверка отсутствий изменений в состоянии после отказа:
```powershell
curl.exe -s http://127.0.0.1:8000/state
```

5. Отмена первого резерва:
```powershell
curl.exe -s -X DELETE http://127.0.0.1:8000/reservations/r1
```

6. Повторная попытка резервирования под ID ``` r2 ```, но уже после отказа ``` r1 ``` от резерва:
```powershell
curl.exe --% -s -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d "{\"id\":\"r2\",\"sku\":\"A\",\"quantity\":1}"
```

7. Проверка итогового состояния:
```powershell
curl.exe -s http://127.0.0.1:8000/state
```

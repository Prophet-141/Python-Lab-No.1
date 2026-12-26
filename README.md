# Лабораторная работа по Python. Вариант 1 - "Последняя коробка". 25КНТ-1 - Куракин Андрей
Сервис REST API на базе FastAPI для резервирования товаров, отмены резервов и проверки остатка находящихся в наличии товаров.

## Описание работы
Сам сервис по сути состоит из двух файлов ``` business.py ``` и ``` app.py ```.
* ``` business.py ``` - класс бизнес-логики ``` 'ReservationService' ``` и исключение ``` 'BusinessError' ```
* ``` app.py ``` - HTTP-слой на FastAPI: создаёт приложение, загружает начальные данные из JSON-файла, создаёт экземпляр ``` 'ReservationService' ``` и объявляет возможные маршруты:
  * POST /reservations - резервирование товара;
  * DELETE /reservations/{reservation_id} - отмена активного резерва и возвращение товара в остаток;
  * GET /state - текущее состояние товаров (сколько свободно от брони и ID клиентов, зарезервировавших их).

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
```bash
python -m venv .venv
source .venv/bin/activate
```

3. Установите зависимости
```powershell
python -m pip install -r requirements-dev.txt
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
$env:APP_CONFIG = "path\to\custom_config.json"
```
* Linux (Bash)
```bash
export APP_CONFIG=path/to/custom_config.json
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
Ответ: код - ``` 200 ```, текст - ``` {"available": {"A": 5}, "active_ids": []} ```.

2. Резервирование 5 (т.е. всех доступных) единиц товара ``` A ``` под ID ``` r1 ```:
```powershell
curl.exe --% -s -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d "{\"id\":\"r1\",\"sku\":\"A\",\"quantity\":5}"
```
Ответ: код - ``` 201 ```, текст - ``` {"id": "r1"} ```. 

3. Попытка резервирования ещё 1 единицы товара при отсутствии остатка под ID ``` r2 ```:
```powershell
curl.exe --% -s -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d "{\"id\":\"r2\",\"sku\":\"A\",\"quantity\":1}"
```
Ответ: код - ``` 409 ```, текст - ``` {"detail": "insufficient_stock"} ```.

4. Проверка отсутствий изменений в состоянии после отказа:
```powershell
curl.exe -s http://127.0.0.1:8000/state
```
Ответ: код - ``` 200 ```, текст - ``` {"available": {"A": 0}, "active_ids": ["r1"]} ```.

5. Отмена первого резерва:
```powershell
curl.exe -s -X DELETE http://127.0.0.1:8000/reservations/r1
```
Ответ: код - ``` 204 ```, текста нет.

6. Повторная попытка резервирования под ID ``` r2 ```, но уже после отказа ``` r1 ``` от резерва:
```powershell
curl.exe --% -s -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d "{\"id\":\"r2\",\"sku\":\"A\",\"quantity\":1}"
```
Ответ: код - ``` 201 ```, текст - ``` {"id": "r2"} ```.

7. Проверка итогового состояния:
```powershell
curl.exe -s http://127.0.0.1:8000/state
```
Ответ: код - ``` 200 ```, текст - ``` {"available": {"A": 4}, "active_ids": ["r2"]} ```.

## GitHub Actions
* [Упавший из-за теста запуск](https://github.com/Prophet-141/Python-Lab-No.1/actions/runs/51995379255/job/160762910100)
* [Успешный запуск после исправления](https://github.com/Prophet-141/Python-Lab-No.1/actions/runs/51996427038/job/160766235130)

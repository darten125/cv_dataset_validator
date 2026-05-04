# cv_dataset_validator

`cv_dataset_validator` — локальное Python-приложение для автоматизированной проверки качества датасетов компьютерного зрения.

Сейчас поддерживаются датасеты object detection в YOLO-формате. Приложение принимает путь к датасету, запускает набор проверок и сохраняет отчёты по найденным проблемам.

## Что проверяется

- отсутствующие изображения и label-файлы;
- битые изображения;
- неподдерживаемые расширения изображений;
- ошибки в строках YOLO-разметки;
- некорректные `class_id`;
- невалидные bounding boxes;
- базовые проблемы со split-структурой датасета;
- простые exact-дубликаты изображений.

## Установка

```powershell
pip install -r requirements.txt
```

## Запуск

```powershell
python main.py D:\path\to\dataset
```

По умолчанию отчёты сохраняются в папку `outputs`.

Дополнительно можно выбрать форматы отчётов:

```powershell
python main.py D:\path\to\dataset --reports json csv html
```

Если нужно сохранить отчёты в другую папку:

```powershell
python main.py D:\path\to\dataset --output-dir D:\path\to\reports
```

## Входные данные

На вход подаётся путь к корню локального YOLO detection dataset. В корне должен быть файл `data.yaml` с описанием классов.

Поддерживаются два популярных layout'а:

```text
dataset/
  train/images/
  train/labels/
  val/images/
  val/labels/
```

и:

```text
dataset/
  images/train/
  labels/train/
  images/val/
  labels/val/
```

`valid` можно использовать как alias для `val`.

## Выходные данные

Приложение формирует:

- краткий вывод в консоль;
- JSON-отчёт;
- CSV со списком findings;
- простой HTML-отчёт.

## Тесты

```powershell
python -m pytest tests
```

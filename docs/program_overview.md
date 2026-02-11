## Обзор обучающей программы на collections (подробно и "по‑человечески")

Эта документация написана так, чтобы в ней разобрался человек,
который **только начинает** знакомство с модулем `collections`.
Задача текста — объяснить не только "что делает код", но и **зачем это сделано именно так**.

---

### 1. Что вообще делает программа `collections_demo.py`

`collections_demo.py` — это **консольная программа** (CLI-приложение).
Мы запускаем её из командной строки и передаём параметры:

```bash
python collections_demo.py counter "hello world hello python hello"
```

Эта строка содержит:

- `python` — запуск интерпретатора Python;
- `collections_demo.py` — имя файла с программой;
- `counter` — **подкоманда** (какой контейнер демонстрировать);
- `"hello world hello python hello"` — текст для анализа.

Программа демонстрирует **пять контейнеров из `collections`**,
каждый через свою подкоманду:

| Подкоманда | Контейнер | Что делает |
|------------|-----------|------------|
| `counter` | `Counter` | Подсчитывает частоту слов |
| `deque` | `deque` | Создаёт двустороннюю очередь |
| `namedtuple` | `namedtuple` | Создаёт именованный кортеж |
| `defaultdict` | `defaultdict` | Группирует данные |
| `ordereddict` | `OrderedDict` | Упорядочивает словарь |

---

### 2. Общая архитектура программы (из каких блоков она состоит)

Внутри `collections_demo.py` есть несколько важных частей:

1. **Dataclass `AppConfig`** — контейнер глобальных настроек:
   хранит `verbose` (подробный вывод) и `output` (путь для сохранения в файл).

2. **Функция `build_parser()`** — сердце программы.
   Она создаёт `ArgumentParser` и описывает все подкоманды и аргументы.

3. **Функция `main()`** — точка входа.
   Разбирает аргументы, создаёт конфигурацию и запускает нужный обработчик.

4. **Функции-обработчики подкоманд**:
   - `handle_counter()` — логика для `Counter`;
   - `handle_deque()` — логика для `deque`;
   - `handle_namedtuple()` — логика для `namedtuple`;
   - `handle_defaultdict()` — логика для `defaultdict`;
   - `handle_ordereddict()` — логика для `OrderedDict`.

5. **Функция `write_output()`** — единое место вывода:
   в консоль или в файл, с рамкой из символов `=`.

---

### 3. Подкоманда `counter` — подсчёт частоты слов

```python
counter_group = counter_cmd.add_mutually_exclusive_group(required=True)
counter_group.add_argument("text", nargs="?", default=None, help="текст для анализа")
counter_group.add_argument("-f", "--file", type=Path, help="путь к файлу")
```

Здесь используется **взаимно исключающая группа**:
пользователь передаёт либо текст, либо путь к файлу, но не оба.

В обработчике `handle_counter()`:

```python
words = text.lower().split()
counter = Counter(words)
```

- `Counter(words)` — одна строка, и у нас есть словарь частот;
- `counter.most_common(N)` — получить N самых частых слов;
- вывод включает текстовую "диаграмму" из символов `█`.

Флаг `--top N` позволяет ограничить вывод:

```bash
python collections_demo.py counter "a b a c a b" --top 2
```

---

### 4. Подкоманда `deque` — двусторонняя очередь

```python
deque_cmd.add_argument("items", nargs="+", help="элементы для deque")
deque_cmd.add_argument("--maxlen", type=int, help="максимальная длина")
deque_cmd.add_argument("--rotate", type=int, default=0, help="вращение")
deque_cmd.add_argument("--reverse", action="store_true", help="развернуть")
```

- `nargs="+"` — одна или больше позиционных значений;
- `--maxlen` — при заполнении лишние элементы вытесняются;
- `--rotate` — поворот: `2` = два последних уходят в начало;
- `--reverse` — полный разворот.

В обработчике `handle_deque()`:

```python
d = deque(items, maxlen=maxlen)
d.rotate(args.rotate)
d.reverse()
```

Программа показывает результат каждого шага
и выводит справку по доступным операциям `deque`.

---

### 5. Подкоманда `namedtuple` — именованные кортежи

```python
nt_cmd.add_argument("--fields", required=True, help='имена полей, например: "name age city"')
nt_cmd.add_argument("--values", required=True, help='значения, например: "Alice 30 Moscow"')
```

В обработчике `handle_namedtuple()`:

```python
RecordType = namedtuple(type_name, fields)
record = RecordType(*values)
```

- `namedtuple(type_name, fields)` — **создаёт новый тип**;
- `RecordType(*values)` — создаёт экземпляр этого типа.

Программа демонстрирует:

- доступ к полям по имени (`.name`, `.age`);
- преобразование в словарь (`_asdict()`);
- создание модифицированной копии (`_replace()`);
- обращение как к кортежу (`tuple(record)`).

---

### 6. Подкоманда `defaultdict` — группировка данных

```python
dd_cmd.add_argument("pairs", help='пары ключ:значение, например: "fruit:apple fruit:banana"')
dd_cmd.add_argument("--sort", action="store_true", help="сортировать по ключу")
```

В обработчике `handle_defaultdict()`:

```python
dd = defaultdict(list)
for pair in raw_pairs:
    key, value = pair.split(":", 1)
    dd[key].append(value)
```

- При первом обращении к `dd["fruit"]` автоматически создаётся `[]`;
- Не нужна проверка `if key not in dd`.

Программа также демонстрирует обращение к несуществующему ключу:

```python
_ = dd["новый_ключ"]
# автоматически создан пустой список!
```

---

### 7. Подкоманда `ordereddict` — упорядоченный словарь

```python
od_cmd.add_argument("pairs", help='пары ключ:значение, например: "a:1 b:2 c:3"')
od_cmd.add_argument("--move-to-end", metavar="KEY", help="переместить ключ в конец")
od_cmd.add_argument("--move-to-start", metavar="KEY", help="переместить ключ в начало")
```

В обработчике `handle_ordereddict()`:

```python
od = OrderedDict()
for pair in raw_pairs:
    key, value = pair.split(":", 1)
    od[key] = value
```

Ключевые демонстрации:

- `move_to_end(key)` — перемещение в конец;
- `move_to_end(key, last=False)` — перемещение в начало;
- сравнение двух `OrderedDict` с одинаковым содержимым, но разным порядком → `False`;
- сравнение обычных `dict` с разным порядком → `True`.

---

### 8. Функция `write_output()` — единый "центр вывода" с рамкой

```python
frame = "=" * 55
text = "\n".join([frame, *lines, frame])
```

- `frame` — строка из 55 символов `=`;
- все результаты обёрнуты в рамку;
- если указан `--output PATH` — результат записывается в файл.

Это важная инженерная идея: **всё форматирование в одном месте**.

---

### 9. Функция `main()` — как программа реагирует на запуск

1. Создаём парсер: `parser = build_parser()`.
2. Разбираем аргументы: `args = parser.parse_args(argv)`.
3. Собираем конфигурацию: `config = get_config(args)`.
4. Вызываем обработчик: `args.func(args, config)`.

Обработка ошибок:

- `SystemExit` — для сообщений об ошибках бизнес-логики;
- общий `Exception` — чтобы программа не падала "грязно".

---

### 10. Итог: чему конкретно учит эта программа

1. **Как выбирать контейнер**: `Counter` для подсчёта, `deque` для очереди,
   `namedtuple` для структур, `defaultdict` для группировки, `OrderedDict` для порядка.
2. **Как структурировать CLI-приложение**: парсер отдельно, обработчики отдельно, вывод отдельно.
3. **Как работать с разными типами аргументов**: текст, файл, числа, флаги.
4. **Как обрабатывать ошибки**: валидация ввода, дружелюбные сообщения.
5. **Как делать вывод наглядным**: рамки, диаграммы, таблицы.

По сути, `collections_demo.py` — это не просто перечисление контейнеров,
а **мини-шаблон для утилит обработки данных**, который можно взять за основу
и адаптировать под реальные задачи.



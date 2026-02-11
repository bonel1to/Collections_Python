"""
collections_demo.py

Обучающая программа для знакомства с модулем collections.

Показывает:
- Counter — подсчёт частоты элементов;
- deque — двусторонняя очередь с ограничением длины и вращением;
- namedtuple — именованные кортежи вместо обычных кортежей;
- defaultdict — словарь со значением по умолчанию;
- OrderedDict — словарь с гарантированным порядком и перемещением ключей;
- подкоманды (subparsers) с отдельными обработчиками;
- разбор аргументов из файла (fromfile_prefix_chars);
- оформление вывода в виде аккуратных текстовых блоков.
"""

from __future__ import annotations

import argparse
import sys
import io

# Безопасная настройка UTF-8 для вывода на Windows
if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from collections import Counter, deque, namedtuple, defaultdict, OrderedDict
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class AppConfig:
    verbose: bool
    output: str | None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="collections-demo",
        description=(
            "Обучающий пример использования модуля collections.\n"
            "Программа демонстрирует несколько подкоманд, каждая из которых\n"
            "посвящена одному контейнеру из collections."
        ),
        epilog=(
            "Примеры использования:\n"
            '  collections-demo counter "hello world hello python hello"\n'
            "  collections-demo deque 1 2 3 4 5 --maxlen 3\n"
            '  collections-demo namedtuple --fields "name age city" --values "Alice 30 Moscow"\n'
            '  collections-demo defaultdict "fruit:apple fruit:banana color:red"\n'
            '  collections-demo ordereddict "a:1 b:2 c:3" --move-to-end a\n'
            "  collections-demo @args.txt  (аргументы из файла)"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        fromfile_prefix_chars="@",
    )

    # Глобальные опции
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="подробный вывод (дополнительная отладочная информация)",
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="PATH",
        help="если указано — вывод сохранить в файл, а не в стандартный вывод",
    )

    # Подкоманды
    subparsers = parser.add_subparsers(
        title="подкоманды",
        dest="command",
        required=True,
        metavar="COMMAND",
        help="контейнер из collections для демонстрации",
    )

    # --- Подкоманда counter ---
    counter_cmd = subparsers.add_parser(
        "counter",
        help="подсчёт частоты элементов (Counter)",
        description="Подсчитывает, сколько раз встречается каждый элемент в тексте.",
    )
    counter_group = counter_cmd.add_mutually_exclusive_group(required=True)
    counter_group.add_argument(
        "text",
        nargs="?",
        default=None,
        help="текст для анализа (слова через пробел)",
    )
    counter_group.add_argument(
        "-f",
        "--file",
        type=Path,
        metavar="PATH",
        help="путь к текстовому файлу для анализа",
    )
    counter_cmd.add_argument(
        "--top",
        type=int,
        default=0,
        metavar="N",
        help="показать только N самых частых элементов (по умолчанию — все)",
    )
    counter_cmd.set_defaults(func=handle_counter)

    # --- Подкоманда deque ---
    deque_cmd = subparsers.add_parser(
        "deque",
        help="двусторонняя очередь (deque)",
        description="Демонстрирует создание deque, ограничение длины и вращение.",
    )
    deque_cmd.add_argument(
        "items",
        nargs="+",
        help="элементы для помещения в deque",
    )
    deque_cmd.add_argument(
        "--maxlen",
        type=int,
        default=None,
        metavar="N",
        help="максимальная длина deque (лишние элементы вытесняются)",
    )
    deque_cmd.add_argument(
        "--rotate",
        type=int,
        default=0,
        metavar="N",
        help="на сколько позиций повернуть deque (положительное — вправо, отрицательное — влево)",
    )
    deque_cmd.add_argument(
        "--reverse",
        action="store_true",
        help="развернуть deque в обратном порядке",
    )
    deque_cmd.set_defaults(func=handle_deque)

    # --- Подкоманда namedtuple ---
    nt_cmd = subparsers.add_parser(
        "namedtuple",
        help="именованные кортежи (namedtuple)",
        description="Создаёт namedtuple с указанными полями и значениями.",
    )
    nt_cmd.add_argument(
        "--name",
        default="Record",
        help="имя типа (по умолчанию Record)",
    )
    nt_cmd.add_argument(
        "--fields",
        required=True,
        help='имена полей через пробел (в кавычках), например: "name age city"',
    )
    nt_cmd.add_argument(
        "--values",
        required=True,
        help='значения полей через пробел (в кавычках), например: "Alice 30 Moscow"',
    )
    nt_cmd.set_defaults(func=handle_namedtuple)

    # --- Подкоманда defaultdict ---
    dd_cmd = subparsers.add_parser(
        "defaultdict",
        help="словарь со значением по умолчанию (defaultdict)",
        description=(
            "Группирует пары ключ:значение с помощью defaultdict(list).\n"
            'Пары задаются в формате "ключ:значение" через пробел.'
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    dd_cmd.add_argument(
        "pairs",
        help='пары ключ:значение через пробел, например: "fruit:apple fruit:banana color:red"',
    )
    dd_cmd.add_argument(
        "--sort",
        action="store_true",
        help="отсортировать группы по ключу",
    )
    dd_cmd.set_defaults(func=handle_defaultdict)

    # --- Подкоманда ordereddict ---
    od_cmd = subparsers.add_parser(
        "ordereddict",
        help="упорядоченный словарь (OrderedDict)",
        description=(
            "Создаёт OrderedDict из пар ключ:значение и демонстрирует\n"
            "перемещение ключей и сравнение порядка."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    od_cmd.add_argument(
        "pairs",
        help='пары ключ:значение через пробел, например: "a:1 b:2 c:3"',
    )
    od_cmd.add_argument(
        "--move-to-end",
        metavar="KEY",
        help="переместить указанный ключ в конец словаря",
    )
    od_cmd.add_argument(
        "--move-to-start",
        metavar="KEY",
        help="переместить указанный ключ в начало словаря",
    )
    od_cmd.set_defaults(func=handle_ordereddict)

    return parser


def get_config(args: argparse.Namespace) -> AppConfig:
    return AppConfig(verbose=bool(getattr(args, "verbose", False)), output=args.output)


def write_output(lines: List[str], config: AppConfig) -> None:
    """
    Единая точка вывода результатов.

    Все результаты оборачиваются в "рамку" из символов,
    чтобы визуально отделять блоки информации друг от друга.
    """
    frame = "=" * 55
    text = "\n".join([frame, *lines, frame])

    if config.output:
        path = Path(config.output)
        path.write_text(text, encoding="utf-8")
        print(f"[INFO] Результат записан в файл: {path}")
    else:
        print(text)


# ─── Обработчики подкоманд ───────────────────────────────────────────

def handle_counter(args: argparse.Namespace, config: AppConfig) -> None:
    """Подкоманда counter: подсчёт частоты элементов."""
    if args.file:
        path: Path = args.file
        if not path.exists():
            raise SystemExit(f"Файл не найден: {path}")
        if not path.is_file():
            raise SystemExit(f"Ожидался файл, но это не файл: {path}")
        text = path.read_text(encoding="utf-8")
    else:
        text = args.text

    words = text.lower().split()
    counter = Counter(words)

    header = "Блок Counter: подсчёт частоты слов"
    lines = [header, "-" * len(header)]

    if config.verbose:
        lines.append(f"[DEBUG] Всего слов: {len(words)}")
        lines.append(f"[DEBUG] Уникальных: {len(counter)}")

    if args.top > 0:
        most_common = counter.most_common(args.top)
        lines.append(f"Топ-{args.top} самых частых слов:")
    else:
        most_common = counter.most_common()
        lines.append("Все слова по частоте:")

    max_word_len = max(len(w) for w, _ in most_common) if most_common else 0
    for word, count in most_common:
        bar = "#" * count
        lines.append(f"  {word:<{max_word_len}}  {count:>3}  {bar}")

    write_output(lines, config)


def handle_deque(args: argparse.Namespace, config: AppConfig) -> None:
    """Подкоманда deque: двусторонняя очередь."""
    items = args.items
    maxlen = args.maxlen

    header = "Блок deque: двусторонняя очередь"
    lines = [header, "-" * len(header)]

    d = deque(items, maxlen=maxlen)
    lines.append(f"Исходные элементы: {list(args.items)}")
    if maxlen is not None:
        lines.append(f"maxlen={maxlen} → deque после заполнения: {list(d)}")

    if config.verbose:
        lines.append(f"[DEBUG] Длина deque: {len(d)}")
        lines.append(f"[DEBUG] maxlen: {d.maxlen}")

    if args.rotate != 0:
        d.rotate(args.rotate)
        direction = "вправо" if args.rotate > 0 else "влево"
        lines.append(f"rotate({args.rotate}) ({direction}): {list(d)}")

    if args.reverse:
        d.reverse()
        lines.append(f"reverse(): {list(d)}")

    lines.append("")
    lines.append("Доступные операции deque:")
    lines.append("  append(x)      — добавить справа")
    lines.append("  appendleft(x)  — добавить слева")
    lines.append("  pop()          — удалить справа")
    lines.append("  popleft()      — удалить слева")
    lines.append("  rotate(n)      — повернуть на n позиций")
    lines.append("  reverse()      — развернуть")

    write_output(lines, config)


def handle_namedtuple(args: argparse.Namespace, config: AppConfig) -> None:
    """Подкоманда namedtuple: именованные кортежи."""
    type_name = args.name
    fields = args.fields.split()
    values = args.values.split()

    if len(fields) != len(values):
        raise SystemExit(
            f"Количество полей ({len(fields)}) не совпадает "
            f"с количеством значений ({len(values)})"
        )

    RecordType = namedtuple(type_name, fields)
    record = RecordType(*values)

    header = f"Блок namedtuple: {type_name}"
    lines = [header, "-" * len(header)]

    if config.verbose:
        lines.append(f"[DEBUG] Тип: {type_name}")
        lines.append(f"[DEBUG] Поля: {fields}")

    lines.append(f"Создан: {record}")
    lines.append("")
    lines.append("Доступ к полям:")
    max_field_len = max(len(f) for f in fields)
    for field in fields:
        value = getattr(record, field)
        lines.append(f"  .{field:<{max_field_len}} = {value}")

    lines.append("")
    lines.append(f"Как словарь: {record._asdict()}")
    lines.append(f"Как кортеж: {tuple(record)}")

    replaced = record._replace(**{fields[0]: "ИЗМЕНЕНО"})
    lines.append(f"_replace({fields[0]}='ИЗМЕНЕНО'): {replaced}")

    write_output(lines, config)


def handle_defaultdict(args: argparse.Namespace, config: AppConfig) -> None:
    """Подкоманда defaultdict: словарь со значением по умолчанию."""
    raw_pairs = args.pairs.split()
    dd = defaultdict(list)
    errors = []

    for pair in raw_pairs:
        if ":" not in pair:
            errors.append(f"  Неверный формат: '{pair}' (ожидается ключ:значение)")
            continue
        key, value = pair.split(":", 1)
        dd[key].append(value)

    header = "Блок defaultdict: группировка данных"
    lines = [header, "-" * len(header)]

    if errors:
        lines.append("Предупреждения:")
        lines.extend(errors)
        lines.append("")

    if config.verbose:
        lines.append(f"[DEBUG] Всего пар: {len(raw_pairs)}")
        lines.append(f"[DEBUG] Групп: {len(dd)}")

    lines.append("Результат группировки (defaultdict(list)):")

    keys = sorted(dd.keys()) if args.sort else list(dd.keys())
    max_key_len = max(len(k) for k in keys) if keys else 0
    for key in keys:
        values = dd[key]
        lines.append(f"  {key:<{max_key_len}} -> {values}")

    lines.append("")
    lines.append("Обращение к несуществующему ключу:")
    _ = dd["новый_ключ"]
    lines.append(f'  dd["новый_ключ"] -> {dd["новый_ключ"]}  (автоматически создан!)')

    write_output(lines, config)


def handle_ordereddict(args: argparse.Namespace, config: AppConfig) -> None:
    """Подкоманда ordereddict: упорядоченный словарь."""
    raw_pairs = args.pairs.split()
    od = OrderedDict()

    for pair in raw_pairs:
        if ":" not in pair:
            raise SystemExit(f"Неверный формат: '{pair}' (ожидается ключ:значение)")
        key, value = pair.split(":", 1)
        od[key] = value

    header = "Блок OrderedDict: упорядоченный словарь"
    lines = [header, "-" * len(header)]

    lines.append(f"Исходный порядок: {list(od.items())}")

    if config.verbose:
        lines.append(f"[DEBUG] Количество элементов: {len(od)}")

    if args.move_to_end:
        key = args.move_to_end
        if key not in od:
            raise SystemExit(f"Ключ '{key}' не найден в словаре")
        od.move_to_end(key)
        lines.append(f"move_to_end('{key}'):       {list(od.items())}")

    if args.move_to_start:
        key = args.move_to_start
        if key not in od:
            raise SystemExit(f"Ключ '{key}' не найден в словаре")
        od.move_to_end(key, last=False)
        lines.append(f"move_to_end('{key}', last=False):  {list(od.items())}")

    # Демонстрация сравнения порядка
    lines.append("")
    lines.append("Сравнение порядка:")
    od2 = OrderedDict(reversed(list(od.items())))
    lines.append(f"  od1 = {list(od.items())}")
    lines.append(f"  od2 = {list(od2.items())}  (обратный порядок)")
    lines.append(f"  od1 == od2 -> {od == od2}")
    lines.append(f"  dict(od1) == dict(od2) -> {dict(od) == dict(od2)}")
    lines.append("")
    lines.append("Вывод: OrderedDict учитывает порядок при сравнении,")
    lines.append("       обычный dict — нет.")

    write_output(lines, config)


# ─── Точка входа ─────────────────────────────────────────────────────

def main(argv: list[str] | None = None) -> int:
    parser = build_parser()

    if argv is None:
        argv = sys.argv[1:]

    args = parser.parse_args(argv)
    config = get_config(args)

    # Каждая подкоманда записывает в args.func обработчик
    if not hasattr(args, "func"):
        parser.print_help()
        return 1

    try:
        args.func(args, config)
    except SystemExit as e:
        # Перехватываем SystemExit, чтобы показать дружелюбное сообщение
        if e.code:
            print(f"[ERROR] {e}")
        return int(e.code) if isinstance(e.code, int) else 1
    except Exception as e:  # общая защита (для учебных целей)
        print(f"[UNEXPECTED ERROR] {e}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

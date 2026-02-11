from __future__ import annotations

import json
import sys
import time
from collections import Counter, deque, namedtuple, defaultdict, OrderedDict
from datetime import datetime
from pathlib import Path
from typing import List, Dict

from rich import box
from rich.console import Console
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.traceback import install

# Включаем красивый вывод трассировок ошибок
install(show_locals=True)

console = Console()
DATA_FILE = Path("contacts.json")

# Именованный кортеж для хранения контакта
Contact = namedtuple("Contact", ["id", "name", "phone", "email", "category", "created_at"])


class ContactManager:
    """
    Менеджер контактов, демонстрирующий контейнеры из модуля collections:

    - namedtuple (Contact)    — структурированное хранение контакта
    - defaultdict(list)       — группировка по категориям
    - Counter                 — статистика по категориям
    - deque(maxlen=...)       — история последних действий
    - OrderedDict             — упорядоченный вывод
    """

    def __init__(self, path: Path) -> None:
        self.path = path
        self.contacts: List[Contact] = []
        self.history: deque = deque(maxlen=20)
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            self.contacts = []
            return
        try:
            with self.path.open("r", encoding="utf-8") as f:
                raw = json.load(f)
            self.contacts = [Contact(**item) for item in raw]
        except Exception as e:
            console.print(
                Panel.fit(
                    f"[red]Ошибка чтения файла данных:[/red] {e}\n"
                    f"Файл: {self.path.resolve()}",
                    title="Ошибка",
                    border_style="red",
                )
            )
            self.contacts = []

    def _save(self) -> None:
        data = [c._asdict() for c in self.contacts]
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _log_action(self, action: str) -> None:
        """Добавляет действие в историю (deque с ограничением длины)."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.history.append(f"[{timestamp}] {action}")

    def next_id(self) -> int:
        if not self.contacts:
            return 1
        return max(c.id for c in self.contacts) + 1

    def add(self, name: str, phone: str, email: str, category: str) -> Contact:
        now = datetime.now().isoformat(timespec="seconds")
        contact = Contact(
            id=self.next_id(),
            name=name,
            phone=phone,
            email=email,
            category=category,
            created_at=now,
        )
        self.contacts.append(contact)
        self._save()
        self._log_action(f"Добавлен: {name} ({category})")
        return contact

    def delete(self, contact_id: int) -> bool:
        before = len(self.contacts)
        name = ""
        for c in self.contacts:
            if c.id == contact_id:
                name = c.name
                break
        self.contacts = [c for c in self.contacts if c.id != contact_id]
        if len(self.contacts) == before:
            return False
        self._save()
        self._log_action(f"Удалён: {name} (ID={contact_id})")
        return True

    def find(self, contact_id: int) -> Contact | None:
        for c in self.contacts:
            if c.id == contact_id:
                return c
        return None

    def search(self, query: str) -> List[Contact]:
        q = query.lower()
        return [
            c for c in self.contacts
            if q in c.name.lower() or q in c.phone or q in c.email.lower()
        ]

    def all(self) -> List[Contact]:
        return list(self.contacts)

    def by_category(self) -> Dict[str, List[Contact]]:
        """Группировка по категориям с помощью defaultdict(list)."""
        groups = defaultdict(list)
        for c in self.contacts:
            groups[c.category].append(c)
        return dict(groups)

    def category_stats(self) -> Counter:
        """Статистика по категориям с помощью Counter."""
        return Counter(c.category for c in self.contacts)

    def ordered_contacts(self) -> OrderedDict:
        """Контакты, упорядоченные по имени, в OrderedDict."""
        sorted_contacts = sorted(self.contacts, key=lambda c: c.name.lower())
        od = OrderedDict()
        for c in sorted_contacts:
            od[c.id] = c
        return od


def render_contacts_table(contacts: List[Contact], title: str = "Контакты") -> None:
    """Выводит контакты в виде красивой таблицы Rich."""
    table = Table(
        title=title,
        box=box.MINIMAL_DOUBLE_HEAD,
        show_lines=True,
        header_style="bold cyan",
    )
    table.add_column("ID", justify="right", style="bold")
    table.add_column("Имя", style="white")
    table.add_column("Телефон", style="green")
    table.add_column("Email", style="blue")
    table.add_column("Категория", style="magenta")
    table.add_column("Создан", style="dim")

    category_colors = {
        "Семья": "red",
        "Друзья": "yellow",
        "Работа": "blue",
        "Учёба": "green",
        "Другое": "white",
    }

    for c in contacts:
        cat_color = category_colors.get(c.category, "white")
        table.add_row(
            str(c.id),
            c.name,
            c.phone,
            c.email,
            f"[{cat_color}]{c.category}[/]",
            c.created_at,
        )

    if not contacts:
        console.print(Panel("Контактов пока нет", title=title, border_style="yellow"))
    else:
        console.print(table)


def show_header() -> None:
    console.print(
        Panel.fit(
            "[bold cyan]Менеджер контактов на базе модуля collections[/bold cyan]\n"
            "[dim]Демонстрация: namedtuple, defaultdict, Counter, deque, OrderedDict[/dim]",
            border_style="cyan",
        )
    )


def show_menu() -> str:
    console.print(
        Panel.fit(
            "\n".join(
                [
                    "[bold]1[/bold] — Показать все контакты",
                    "[bold]2[/bold] — Добавить контакт",
                    "[bold]3[/bold] — Удалить контакт",
                    "[bold]4[/bold] — Поиск контактов",
                    "[bold]5[/bold] — Группировка по категориям (defaultdict)",
                    "[bold]6[/bold] — Статистика категорий (Counter)",
                    "[bold]7[/bold] — Алфавитный порядок (OrderedDict)",
                    "[bold]8[/bold] — История действий (deque)",
                    "[bold]9[/bold] — Импорт демо-данных (с прогресс-баром)",
                    "[bold]0[/bold] — Выход",
                ]
            ),
            title="Меню",
            border_style="green",
        )
    )
    return Prompt.ask(
        "Выберите пункт",
        choices=["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"],
        default="1",
    )


def add_contact_flow(mgr: ContactManager) -> None:
    console.print("[bold]Добавление нового контакта[/bold]")
    name = Prompt.ask("Имя").strip()
    if not name:
        console.print("[red]Имя не может быть пустым[/red]")
        return
    phone = Prompt.ask("Телефон", default="").strip()
    email = Prompt.ask("Email", default="").strip()
    category = Prompt.ask(
        "Категория",
        choices=["Семья", "Друзья", "Работа", "Учёба", "Другое"],
        default="Другое",
    )
    contact = mgr.add(name, phone, email, category)
    console.print(
        Panel.fit(
            f"Контакт [bold]{contact.name}[/bold] (ID={contact.id}) добавлен",
            border_style="green",
        )
    )


def delete_contact_flow(mgr: ContactManager) -> None:
    if not mgr.all():
        console.print("[yellow]Нет контактов для удаления[/yellow]")
        return

    render_contacts_table(mgr.all(), title="Текущие контакты")
    try:
        contact_id = IntPrompt.ask("Введите ID контакта для удаления")
    except Exception:
        console.print("[red]Неверный ID[/red]")
        return

    contact = mgr.find(contact_id)
    if not contact:
        console.print(f"[red]Контакт с ID={contact_id} не найден[/red]")
        return

    if not Confirm.ask(f"Точно удалить контакт [bold]{contact.name}[/bold]?", default=False):
        console.print("[yellow]Удаление отменено[/yellow]")
        return

    ok = mgr.delete(contact_id)
    if ok:
        console.print("[green]Контакт удалён[/green]")
    else:
        console.print("[red]Не удалось удалить контакт[/red]")


def search_flow(mgr: ContactManager) -> None:
    query = Prompt.ask("Введите запрос для поиска (имя, телефон или email)").strip()
    if not query:
        console.print("[red]Пустой запрос[/red]")
        return
    results = mgr.search(query)
    render_contacts_table(results, title=f"Результаты поиска: '{query}'")


def show_by_category(mgr: ContactManager) -> None:
    """Демонстрация defaultdict: группировка контактов по категориям."""
    groups = mgr.by_category()
    if not groups:
        console.print("[yellow]Нет контактов для группировки[/yellow]")
        return

    console.print(
        Panel.fit(
            "[bold]Группировка с помощью defaultdict(list)[/bold]\n"
            "[dim]Каждая категория автоматически получает пустой список при первом обращении[/dim]",
            border_style="blue",
        )
    )

    for category, contacts in sorted(groups.items()):
        table = Table(
            title=f"📁 {category} ({len(contacts)})",
            box=box.SIMPLE,
            header_style="bold",
        )
        table.add_column("ID", justify="right")
        table.add_column("Имя")
        table.add_column("Телефон")
        table.add_column("Email")
        for c in contacts:
            table.add_row(str(c.id), c.name, c.phone, c.email)
        console.print(table)


def show_stats(mgr: ContactManager) -> None:
    """Демонстрация Counter: статистика по категориям."""
    stats = mgr.category_stats()
    if not stats:
        console.print("[yellow]Нет данных для статистики[/yellow]")
        return

    console.print(
        Panel.fit(
            "[bold]Статистика с помощью Counter[/bold]\n"
            "[dim]Counter автоматически подсчитывает количество каждого элемента[/dim]",
            border_style="blue",
        )
    )

    table = Table(box=box.MINIMAL_DOUBLE_HEAD, header_style="bold cyan")
    table.add_column("Категория", style="white")
    table.add_column("Количество", justify="center", style="bold")
    table.add_column("Диаграмма", style="green")

    for category, count in stats.most_common():
        bar = "█" * count + "░" * (max(stats.values()) - count)
        table.add_row(category, str(count), bar)

    console.print(table)
    console.print(f"\n[dim]Всего контактов: {sum(stats.values())}[/dim]")
    console.print(f"[dim]Самая большая категория: {stats.most_common(1)[0][0]}[/dim]")


def show_ordered(mgr: ContactManager) -> None:
    """Демонстрация OrderedDict: контакты в алфавитном порядке."""
    od = mgr.ordered_contacts()
    if not od:
        console.print("[yellow]Нет контактов[/yellow]")
        return

    console.print(
        Panel.fit(
            "[bold]Упорядоченный вывод с помощью OrderedDict[/bold]\n"
            "[dim]OrderedDict сохраняет порядок вставки и позволяет перемещать ключи[/dim]",
            border_style="blue",
        )
    )

    contacts_list = list(od.values())
    render_contacts_table(contacts_list, title="Контакты (по алфавиту)")


def show_history(mgr: ContactManager) -> None:
    """Демонстрация deque: история последних действий."""
    console.print(
        Panel.fit(
            "[bold]История действий с помощью deque(maxlen=20)[/bold]\n"
            "[dim]deque с maxlen автоматически удаляет старые записи при переполнении[/dim]",
            border_style="blue",
        )
    )

    if not mgr.history:
        console.print("[yellow]История пуста[/yellow]")
        return

    table = Table(box=box.SIMPLE, header_style="bold")
    table.add_column("№", justify="right", style="dim")
    table.add_column("Действие", style="white")

    for i, entry in enumerate(reversed(mgr.history), 1):
        table.add_row(str(i), entry)

    console.print(table)
    console.print(f"\n[dim]Хранится до {mgr.history.maxlen} последних записей[/dim]")


def import_demo_data(mgr: ContactManager) -> None:
    """Импорт демонстрационных данных с прогресс-баром."""
    demo_contacts = [
        ("Андрей Петров", "+7-900-111-22-33", "andrey@mail.ru", "Работа"),
        ("Мария Иванова", "+7-900-222-33-44", "maria@gmail.com", "Семья"),
        ("Дмитрий Сидоров", "+7-900-333-44-55", "dmitry@yandex.ru", "Друзья"),
        ("Елена Козлова", "+7-900-444-55-66", "elena@mail.ru", "Учёба"),
        ("Сергей Волков", "+7-900-555-66-77", "sergey@gmail.com", "Работа"),
        ("Анна Новикова", "+7-900-666-77-88", "anna@yandex.ru", "Семья"),
        ("Павел Морозов", "+7-900-777-88-99", "pavel@mail.ru", "Друзья"),
        ("Ольга Фёдорова", "+7-900-888-99-00", "olga@gmail.com", "Учёба"),
        ("Игорь Алексеев", "+7-900-999-00-11", "igor@yandex.ru", "Работа"),
        ("Наталья Белова", "+7-900-000-11-22", "natasha@mail.ru", "Другое"),
    ]

    if mgr.all():
        if not Confirm.ask("Контакты уже есть. Добавить демо-данные поверх?", default=False):
            console.print("[yellow]Импорт отменён[/yellow]")
            return

    console.print(
        Panel.fit(
            "Импорт демонстрационных контактов с прогресс-баром Rich",
            border_style="blue",
        )
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task("Импорт контактов…", total=len(demo_contacts))
        for name, phone, email, category in demo_contacts:
            mgr.add(name, phone, email, category)
            progress.update(task, advance=1)
            time.sleep(0.3)

    console.print(f"[green]Импортировано {len(demo_contacts)} контактов[/green]")


def main() -> None:
    mgr = ContactManager(DATA_FILE)
    show_header()

    while True:
        try:
            choice = show_menu()
            if choice == "0":
                console.print("[bold cyan]До встречи![/bold cyan]")
                break
            elif choice == "1":
                render_contacts_table(mgr.all(), title="Все контакты")
            elif choice == "2":
                add_contact_flow(mgr)
            elif choice == "3":
                delete_contact_flow(mgr)
            elif choice == "4":
                search_flow(mgr)
            elif choice == "5":
                show_by_category(mgr)
            elif choice == "6":
                show_stats(mgr)
            elif choice == "7":
                show_ordered(mgr)
            elif choice == "8":
                show_history(mgr)
            elif choice == "9":
                import_demo_data(mgr)
        except KeyboardInterrupt:
            console.print("\n[red]Прерывание по Ctrl+C[/red]")
            if Confirm.ask("Выйти из программы?", default=True):
                break
        except Exception as e:
            # Демонстрация обработки ошибок + Rich Traceback
            console.print(
                Panel.fit(
                    f"[red]Непредвиденная ошибка:[/red] {e}",
                    title="Ошибка",
                    border_style="red",
                )
            )


if __name__ == "__main__":
    # Если rich не установлен, это проявится уже при импорте выше.
    try:
        main()
    except ModuleNotFoundError:
        sys.stderr.write(
            "Не установлена библиотека 'rich'. Установите её командой:\n"
            "    pip install rich\n"
        )
        raise

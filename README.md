## Collections Demo

Обучающая консольная программа на Python, демонстрирующая основные возможности стандартного модуля `collections`:
`Counter`, `deque`, `namedtuple`, `defaultdict`, `OrderedDict` и `ChainMap`.

### Цель

Дать практическое понимание того, как использовать специализированные контейнеры из `collections` для решения типовых задач: подсчёта частот, работы с очередями, группировки данных и структурированного хранения.

### Что умеет программа

- **Подкоманда `counter`**: подсчитывает частоту слов в тексте или файле, поддерживает `--top N` для вывода самых частых слов.
- **Подкоманда `deque`**: демонстрирует двустороннюю очередь — добавление, вращение (`--rotate`), ограничение длины (`--maxlen`).
- **Подкоманда `namedtuple`**: создаёт именованные кортежи из переданных данных, выводит их поля и значения.
- **Подкоманда `defaultdict`**: группирует пары «ключ—значение» с помощью `defaultdict(list)`.
- **Подкоманда `ordereddict`**: демонстрирует `OrderedDict`, перемещение ключей и сравнение порядка.

### Установка и запуск

1. Убедитесь, что установлен Python 3.10+.
2. Перейдите в папку проекта:

```bash
cd C:\Users\studentcoll\Desktop\Prac_collections
```

3. Запустите программу:

```bash
python collections_demo.py --help
```

Примеры:

```bash
python collections_demo.py counter "hello world hello python hello world"
python collections_demo.py counter "hello world hello" --top 1
python collections_demo.py deque 1 2 3 4 5 --maxlen 3
python collections_demo.py deque 1 2 3 4 5 --rotate 2
python collections_demo.py namedtuple --fields "name age city" --values "Alice 30 Moscow"
python collections_demo.py defaultdict "fruit:apple fruit:banana color:red fruit:cherry color:blue"
python collections_demo.py ordereddict "a:1 b:2 c:3" --move-to-end a
```

Пример использования файла аргументов (Windows, PowerShell / CMD):

1. Создайте файл `args.txt` рядом с программой, например:

```text
counter
hello world hello python
--top
2
```

2. Запустите:

```bash
python collections_demo.py @args.txt
```



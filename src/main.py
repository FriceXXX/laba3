import typer
from typing import Optional
import sys


from funcs.fibo_funcs import fibo, fibo_recursive
from funcs.factorial_funcs import factorial, factorial_recursive
from funcs.sorting_funcs import bubble_sort, bucket_sort, heap_sort, radix_sort, quick_sort, counting_sort
from stack import Stack

current_array = []
current_stack = None
current_queue = None

def main_callback(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        interactive()

app = typer.Typer(callback=main_callback, help="Алгоритмический мини-пакет")

@app.command()
def factorial_cmd(
        n: int = typer.Argument(..., help="Число для вычисления факториала"),
        recursive: bool = typer.Option(False, "--recursive", "-r", help="Использовать рекурсивный метод")
):
    """Вычислить факториал числа"""
    try:
        if recursive:
            result = factorial_recursive(n)
            method = "рекурсивный"
        else:
            result = factorial(n)
            method = "итеративный"

        typer.echo(f"Факториал {n} ({method}): {result}")
    except ValueError as e:
        typer.echo(f"Ошибка: {e}", err=True)


@app.command()
def fibonacci(
        n: int = typer.Argument(..., help="Номер числа Фибоначчи"),
        recursive: bool = typer.Option(False, "--recursive", "-r", help="Использовать рекурсивный метод")
):
    """Вычислить число Фибоначчи"""
    try:
        if recursive:
            result = fibo_recursive(n)
            method = "рекурсивный"
        else:
            result = fibo(n)
            method = "итеративный"

        typer.echo(f"Фибоначчи({n}) ({method}): {result}")
    except ValueError as e:
        typer.echo(f"Ошибка: {e}", err=True)


@app.command()
def sort(
        algorithm: str = typer.Argument(..., help="Алгоритм сортировки (bubble, quick, counting, radix, bucket, heap)"),
        array: Optional[str] = typer.Argument(None, help="Массив в формате [1,2,3] или 'current' для текущего массива"),
        base: int = typer.Option(10, "--base", "-b", help="Основание для radix sort"),
        buckets: int = typer.Option(None, "--buckets", help="Количество ведер для bucket sort")
):
    """Выполнить сортировку массива"""
    global current_array

    try:
        # Получаем массив для сортировки
        if array is None:
            arr = current_array.copy()
        elif array.lower() == "current":
            arr = current_array.copy()
        elif array.startswith("[") and array.endswith("]"):
            # Парсим массив из строки типа "[1, 2, 3]"
            arr_str = array[1:-1]  # Убираем скобки
            if arr_str.strip():  # Если есть содержимое
                arr = [int(x.strip()) for x in arr_str.split(",")]
            else:
                arr = []
        elif " " in array:
            # Парсим как числа через пробел
            arr = [int(x) for x in array.split()]
        else:
            # Попробуем как одно число
            arr = [int(array)]

        if not arr:
            typer.echo("Массив пуст!", err=True)
            return

        # Выбираем алгоритм сортировки
        algorithm = algorithm.lower()
        if algorithm == "bubble":
            sorted_arr = bubble_sort(arr)
        elif algorithm == "quick":
            sorted_arr = quick_sort(arr)
        elif algorithm == "counting":
            sorted_arr = counting_sort(arr)
        elif algorithm == "radix":
            sorted_arr = radix_sort(arr, base)
        elif algorithm == "bucket":
            # Для bucket sort преобразуем в float
            try:
                float_arr = [float(x) for x in arr]
                if buckets:
                    sorted_arr = bucket_sort(float_arr, buckets)
                else:
                    sorted_arr = bucket_sort(float_arr)
                # Преобразуем обратно в int для консистентности
                sorted_arr = [int(x) if isinstance(x, float) and x.is_integer() else round(x, 4) for x in sorted_arr]
            except ValueError:
                typer.echo("Bucket sort работает только с числами с плавающей точкой", err=True)
                return
        elif algorithm == "heap":
            sorted_arr = heap_sort(arr)
        else:
            typer.echo(f"Неизвестный алгоритм: {algorithm}", err=True)
            return

        typer.echo(f"Исходный массив: {arr}")
        typer.echo(f"Отсортированный массив: {sorted_arr}")

        # Сохраняем результат как текущий массив
        current_array = sorted_arr.copy()

    except ValueError as e:
        typer.echo(f"Ошибка: {e}", err=True)
        typer.echo("Используйте формат: [1,2,3] или '1 2 3' или 'current'", err=True)
    except Exception as e:
        typer.echo(f"Ошибка: {e}", err=True)


@app.command(context_settings={"allow_extra_args": True})
def array(
        ctx: typer.Context,
        action: str = typer.Argument(..., help="Действие (show, set, add, clear)")
):
    """Управление текущим массивом"""
    global current_array

    action = action.lower()

    # Получаем все остальные аргументы как одну строку
    values = " ".join(ctx.args) if ctx.args else ""
    values = values.strip()

    if action == "show":
        if current_array:
            typer.echo(f"Текущий массив ({len(current_array)} элементов):")
            typer.echo(f"{current_array}")
        else:
            typer.echo("Массив пуст")

    elif action == "set":
        if values:
            try:
                # Убираем возможные кавычки в начале и конце
                values = values.strip('"\'')

                # Если значения в квадратных скобках
                if values.startswith("[") and values.endswith("]"):
                    values_str = values[1:-1]
                    if values_str.strip():
                        # Разбиваем по запятым
                        parts = [x.strip() for x in values_str.split(",")]
                        current_array = [int(x) for x in parts if x]
                    else:
                        current_array = []
                else:
                    # Разбиваем по пробелам
                    parts = values.split()
                    current_array = [int(x) for x in parts if x]

                typer.echo(f"Массив установлен: {current_array}")
            except ValueError as e:
                typer.echo(f"Ошибка: все значения должны быть числами. {e}", err=True)
        else:
            typer.echo("Не указаны значения. Используйте: array set [1,2,3] или array set 1 2 3", err=True)

    elif action == "add":
        if values:
            try:
                # Убираем возможные кавычки
                values = values.strip('"\'')

                # Если значения в квадратных скобках
                if values.startswith("[") and values.endswith("]"):
                    values_str = values[1:-1]
                    if values_str.strip():
                        # Разбиваем по запятым
                        parts = [x.strip() for x in values_str.split(",")]
                        to_add = [int(x) for x in parts if x]
                    else:
                        to_add = []
                else:
                    # Разбиваем по пробелам
                    parts = values.split()
                    to_add = [int(x) for x in parts if x]

                current_array.extend(to_add)
                typer.echo(f"Добавлено {len(to_add)} элементов")
                typer.echo(f"Текущий массив: {current_array}")
            except ValueError as e:
                typer.echo(f"Ошибка: все значения должны быть числами. {e}", err=True)
        else:
            typer.echo("Не указаны значения. Используйте: array add [1,2,3] или array add 1 2 3", err=True)

    elif action == "clear":
        current_array = []
        typer.echo("Массив очищен")

    else:
        typer.echo(f"Неизвестное действие: {action}", err=True)


@app.command()
def stack(
        action: str = typer.Argument(..., help="Действие (create, push, pop, peek, min, show, clear)"),
        value: Optional[str] = typer.Argument(None, help="Значение для push")
):
    """Работа со стеком"""
    global current_stack

    if action == "create":
        current_stack = Stack()
        typer.echo("Стек создан")

    elif current_stack is None:
        typer.echo("Стек не создан. Используйте 'stack create'", err=True)
        return

    elif xaction == "push":
        if value is not None:
            try:
                current_stack.push(int(value))
                typer.echo(f"Добавлено значение: {value}")
            except ValueError:
                typer.echo("Значение должно быть целым числом", err=True)
        else:
            typer.echo("Не указано значение. Используйте: stack push <value>", err=True)

    elif action == "pop":
        try:
            val = current_stack.pop()
            typer.echo(f"Извлечено значение: {val}")
        except IndexError as e:
            typer.echo(f"Ошибка: {e}", err=True)

    elif action == "peek":
        try:
            val = current_stack.peek()
            typer.echo(f"Верхний элемент: {val}")
        except IndexError as e:
            typer.echo(f"Ошибка: {e}", err=True)

    elif action == "min":
        try:
            val = current_stack.min()
            typer.echo(f"Минимальный элемент: {val}")
        except IndexError as e:
            typer.echo(f"Ошибка: {e}", err=True)

    elif action == "show":
        typer.echo(f"Размер стека: {len(current_stack)}")
        typer.echo(f"Пуст: {current_stack.is_empty()}")
        if not current_stack.is_empty():
            typer.echo(f"Верхний элемент: {current_stack.peek()}")
            typer.echo(f"Минимальный элемент: {current_stack.min()}")

    elif action == "clear":
        current_stack = None
        typer.echo("Стек удален")

    else:
        typer.echo(f"Неизвестное действие: {action}", err=True)


@app.command()
def interactive():
    """Интерактивный режим"""
    typer.echo("Интерактивный режим алгоритмического мини-пакета")
    typer.echo("Введите команды напрямую (например: 'factorial 5')")
    typer.echo("Или 'help' для списка команд, 'exit' для выхода")

    while True:
        try:
            user_input = input("\n>>> ").strip()

            if user_input.lower() in ['exit', 'quit', 'q']:
                typer.echo("Выход из интерактивного режима")
                break
            elif user_input.lower() == 'help':
                print_help()
                continue
            elif not user_input:
                continue

            # Разбиваем ввод на команду и аргументы
            parts = user_input.split()
            command = parts[0]
            args = parts[1:] if len(parts) > 1 else []

            # Обрабатываем основные команды
            if command == "factorial":
                if not args:
                    typer.echo("Укажите число: factorial <n>")
                    continue
                try:
                    n = int(args[0])
                    recursive = "--recursive" in args or "-r" in args
                    if recursive:
                        result = factorial_recursive(n)
                        method = "рекурсивный"
                    else:
                        result = factorial(n)
                        method = "итеративный"
                    typer.echo(f"Факториал {n} ({method}): {result}")
                except ValueError as e:
                    typer.echo(f"Ошибка: {e}")

            elif command == "fibonacci":
                if not args:
                    typer.echo("Укажите число: fibonacci <n>")
                    continue
                try:
                    n = int(args[0])
                    recursive = "--recursive" in args or "-r" in args
                    if recursive:
                        result = fibo_recursive(n)
                        method = "рекурсивный"
                    else:
                        result = fibo(n)
                        method = "итеративный"
                    typer.echo(f"Фибоначчи({n}) ({method}): {result}")
                except ValueError as e:
                    typer.echo(f"Ошибка: {e}")

            elif command == "sort":
                if len(args) < 1:
                    typer.echo("Укажите алгоритм: sort <algorithm> [массив]")
                    continue

                algorithm = args[0]
                array_str = " ".join(args[1:]) if len(args) > 1 else "current"

                # Парсим массив
                if array_str == "current" and current_array:
                    arr = current_array
                elif array_str.startswith("[") and array_str.endswith("]"):
                    arr_str = array_str[1:-1]  # Убираем скобки
                    if arr_str.strip():
                        arr = [int(x.strip()) for x in arr_str.split(",")]
                    else:
                        arr = []
                elif " " in array_str:
                    arr = [int(x) for x in array_str.split()]
                else:
                    try:
                        arr = [int(array_str)]
                    except:
                        typer.echo(f"Неверный формат массива: {array_str}")
                        continue

                if not arr:
                    typer.echo("Массив пуст!")
                    continue

                # Выполняем сортировку
                if algorithm == "bubble":
                    result = bubble_sort(arr)
                elif algorithm == "quick":
                    result = quick_sort(arr)
                elif algorithm == "heap":
                    result = heap_sort(arr)
                elif algorithm == "counting":
                    result = counting_sort(arr)
                elif algorithm == "radix":
                    result = radix_sort(arr)
                elif algorithm == "bucket":
                    try:
                        float_arr = [float(x) for x in arr]
                        result = bucket_sort(float_arr)
                        result = [int(x) if isinstance(x, float) and x.is_integer() else round(x, 4) for x in result]
                    except ValueError:
                        typer.echo("Bucket sort работает только с числами с плавающей точкой")
                        continue
                else:
                    typer.echo(f"Неизвестный алгоритм: {algorithm}")
                    continue

                typer.echo(f"Исходный: {arr}")
                typer.echo(f"Результат: {result}")
                current_array = result.copy()

            elif command == "array":
                if len(args) < 1:
                    typer.echo("Укажите действие: array <show|set|add|clear>")
                    continue

                action = args[0]

                if action == "show":
                    if current_array:
                        typer.echo(f"Текущий массив: {current_array}")
                    else:
                        typer.echo("Массив пуст")

                elif action == "set":
                    if len(args) < 2:
                        typer.echo("Укажите значения: array set [значения...]")
                        continue

                    # Объединяем все аргументы после 'set'
                    values_str = " ".join(args[1:])

                    # Парсим значения
                    if values_str.startswith("[") and values_str.endswith("]"):
                        values_str = values_str[1:-1]
                        if values_str.strip():
                            try:
                                current_array = [int(x.strip()) for x in values_str.split(",")]
                                typer.echo(f"Массив установлен: {current_array}")
                            except:
                                typer.echo("Ошибка: все значения должны быть числами")
                        else:
                            current_array = []
                            typer.echo("Массив очищен")
                    else:
                        try:
                            current_array = [int(x) for x in values_str.split()]
                            typer.echo(f"Массив установлен: {current_array}")
                        except:
                            typer.echo("Ошибка: все значения должны быть числами")

                elif action == "add":
                    if len(args) < 2:
                        typer.echo("Укажите значения для добавления: array add [значения...]")
                        continue

                    values_str = " ".join(args[1:])

                    if values_str.startswith("[") and values_str.endswith("]"):
                        values_str = values_str[1:-1]
                        if values_str.strip():
                            try:
                                to_add = [int(x.strip()) for x in values_str.split(",")]
                                current_array.extend(to_add)
                                typer.echo(f"Добавлено {len(to_add)} элементов")
                                typer.echo(f"Новый массив: {current_array}")
                            except:
                                typer.echo("Ошибка: все значения должны быть числами")
                    else:
                        try:
                            to_add = [int(x) for x in values_str.split()]
                            current_array.extend(to_add)
                            typer.echo(f"Добавлено {len(to_add)} элементов")
                            typer.echo(f"Новый массив: {current_array}")
                        except:
                            typer.echo("Ошибка: все значения должны быть числами")

                elif action == "clear":
                    current_array = []
                    typer.echo("Массив очищен")

                else:
                    typer.echo(f"Неизвестное действие: {action}")

            elif command == "stack":
                if len(args) < 1:
                    typer.echo("Укажите действие: stack <create|push|pop|peek|min|show|clear>")
                    continue

                action = args[0]
                value = args[1] if len(args) > 1 else None

                # Эмулируем вызов команды stack
                if action == "create":
                    current_stack = Stack()
                    typer.echo("Стек создан")

                elif current_stack is None:
                    typer.echo("Стек не создан. Используйте 'stack create'")
                    continue

                elif action == "push":
                    if value is not None:
                        try:
                            current_stack.push(int(value))
                            typer.echo(f"Добавлено значение: {value}")
                        except ValueError:
                            typer.echo("Значение должно быть целым числом")
                    else:
                        typer.echo("Не указано значение")

                elif action == "pop":
                    try:
                        val = current_stack.pop()
                        typer.echo(f"Извлечено значение: {val}")
                    except IndexError as e:
                        typer.echo(f"Ошибка: {e}")

                elif action == "peek":
                    try:
                        val = current_stack.peek()
                        typer.echo(f"Верхний элемент: {val}")
                    except IndexError as e:
                        typer.echo(f"Ошибка: {e}")

                elif action == "min":
                    try:
                        val = current_stack.min()
                        typer.echo(f"Минимальный элемент: {val}")
                    except IndexError as e:
                        typer.echo(f"Ошибка: {e}")

                elif action == "show":
                    typer.echo(f"Размер стека: {len(current_stack)}")
                    typer.echo(f"Пуст: {current_stack.is_empty()}")
                    if not current_stack.is_empty():
                        typer.echo(f"Верхний элемент: {current_stack.peek()}")
                        typer.echo(f"Минимальный элемент: {current_stack.min()}")

                elif action == "clear":
                    current_stack = None
                    typer.echo("Стек удален")

                else:
                    typer.echo(f"Неизвестное действие: {action}")

            else:
                typer.echo(f"Неизвестная команда: {command}")
                typer.echo("Введите 'help' для списка команд")

        except KeyboardInterrupt:
            typer.echo("\nВыход из интерактивного режима")
            break
        except Exception as e:
            typer.echo(f"Ошибка: {e}")


def print_help():
    """Вывод справки"""
    typer.echo("\nДОСТУПНЫЕ КОМАНДЫ:")
    typer.echo("  factorial <n> [--recursive]  - вычислить факториал")
    typer.echo("  fibonacci <n> [--recursive]  - вычислить число Фибоначчи")
    typer.echo("  sort <algorithm> [массив]    - сортировать массив")
    typer.echo("      алгоритмы: bubble, quick, heap, counting, radix, bucket")
    typer.echo("  array <action> [значения]    - работа с текущим массивом")
    typer.echo("      действия: show, set, add, clear")
    typer.echo("  stack <action> [value]       - работа со стеком")
    typer.echo("      действия: create, push, pop, peek, min, show, clear")
    typer.echo("  help                         - показать эту справку")
    typer.echo("  exit                         - выйти из программы")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.argv.append("interactive")
    app()
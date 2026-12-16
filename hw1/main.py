# === ВАРИАНТ ===
# ДЗ1 · вариант для: aboobass
# Календарь вашей планеты. Годы считаются с нулевого.
#
# Високосность: год високосный, если делится на LEAP_A, кроме тех,
# что делятся на LEAP_B, но делящиеся на LEAP_C — снова високосные.
LEAP_A = 6
LEAP_B = 30
LEAP_C = 90

# Месяцы по порядку: (название, дней в обычный год, дней в високосный год).
# Пользователь вводит номер месяца, первый месяц — номер 1.
MONTHS = [
    ("Сезодиль", 20, 22),
    ("Вумупест", 24, 26),
    (" Геладаль ", 30, 30),
    ("Жисуст", 36, 36),
    ("Долгонуболодарь", 37, 38),
    ("Мекура", 20, 20),
    ("Сопира", 33, 33),
    ("Режена", 33, 33),
    ("Вемур", 38, 38),
    ("ГИНЕЛЬ", 37, 37),
    ("кидодитень", 21, 21),
]

# Дни недели по порядку. Сколько названий — столько дней в неделе.
WEEKDAYS = [
    "Жедник", "Судник", "Видник", "Зожела", "Телитень", "Вишож", "Бединик",
    "Датень",
]

WEEKDAYS_SHORT = [
    "Жд", "Сд", "Вд", "Зж", "Тл", "Вш", "Бд", "Дт",
]

# Каким днём недели было 1-е число первого месяца года 0:
# индекс в списке WEEKDAYS (считая с нуля).
FIRST_WEEKDAY = 2

# Проверьте себя:
#   год 1980 — високосный, в нём 334 дня;
#   год 1830 — не високосный, в нём 329 дней;
#   1-е число месяца №4 в 2064 году — Видник.
# === КОНЕЦ ВАРИАНТА ===


# Программа должна уметь три вещи:
# 1. Пользователь вводит год (через `input()`) — программа отвечает, **високосный он или нет**.
# 2. Для того же года — **сколько в нём дней**.
# 3. Пользователь вводит год и номер месяца — программа печатает **календарь месяца**, ровной таблицей, как это делает команда `cal` в Linux:

print("Выберите вариант работы программы:")
print("1. Узнать, является ли год високосным")
print("2. Узнать количество дней в заданном году")
print("3. Вывести календарь месяца заданного года и месяца")
choice = int(input("Введите номер варианта: "))

if choice == 1:
    # Високосность: год високосный, если делится на LEAP_A, кроме тех,
    # что делятся на LEAP_B, но делящиеся на LEAP_C — снова високосные.
    year = int(input("Введите год: "))
    if year < 0:
        print("Год не может быть отрицательным. Пожалуйста, введите положительное число.")
        exit()
    check_year = year % LEAP_A == 0 and (year % LEAP_B != 0 or year % LEAP_C == 0)
    print(f"Год {year} {'високосный' if check_year else 'не високосный'}")

elif choice == 2:\
    # Подсчет дней в году
    year = int(input("Введите год: "))
    if year < 0:
        print("Год не может быть отрицательным. Пожалуйста, введите положительное число.")
        exit()
    is_leap = year % LEAP_A == 0 and (year % LEAP_B != 0 or year % LEAP_C == 0)
    days_in_year = sum(month[2] if is_leap else month[1] for month in MONTHS)
    print(f"В {year} году {days_in_year} дней")

elif choice == 3:
    year = int(input("Введите год: "))
    month = int(input("Введите номер месяца (1-11): "))
    if year < 0:
        print("Год не может быть отрицательным. Пожалуйста, введите положительное число.")
        exit()
    if month < 1 or month > len(MONTHS):
        print("Неверный номер месяца. Пожалуйста, введите число от 1 до 11.")
        exit()

    is_leap = year % LEAP_A == 0 and (year % LEAP_B != 0 or year % LEAP_C == 0)
    days_in_month = MONTHS[month - 1][2] if is_leap else MONTHS[month - 1][1]

    # Вычисление дня недели для 1-го числа месяца
    total_days = 0
    for year_i in range(year):
        is_leap_year_i = year_i % LEAP_A == 0 and (year_i % LEAP_B != 0 or year_i % LEAP_C == 0)
        total_days += sum(month[2] if is_leap_year_i else month[1] for month in MONTHS)

    total_days_curr_year = sum(MONTHS[m][2] if is_leap else MONTHS[m][1] for m in range(month - 1))

    first_weekday_index = (FIRST_WEEKDAY + total_days + total_days_curr_year) % len(WEEKDAYS)

    # Вывод календаря месяца
    print(f"\n{MONTHS[month - 1][0]} {year}")
    print(" ".join(WEEKDAYS_SHORT))
    print("   " * first_weekday_index, end="")
    for day in range(1, days_in_month + 1):
        print(f"{day:2d} ", end="")
        if (day + first_weekday_index) % len(WEEKDAYS) == 0:
            print()

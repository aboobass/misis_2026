# === ВАРИАНТ ===
# ДЗ2 · вариант для: aboobass
# Журнал трат из общего чата — как есть. Каждая трата делится поровну
# между её участниками. Компания («все») — все люди из ALIASES.
LOG = """
Миша заплатил 8 950 р за аренду машины, на всех
миша заплатил 5 910₽ за ужин, на всех
Пётр — 3 467.50₽, кино, все кроме Марии
Ирина — 999.50 р, квест, все кроме Миши
Миша: уголь и розжиг 1084р, на Марию, Василия, Ирину и Мишу
Петя: дрова 292, на Ирину, Михаила, василия, машу
Мария: вода и снеки 3 763 р, на Васю, Петю и Марию
Миша заплатил 5 910 р за ужин, на всех
ирина — 2 467.00 ₽, бильярд, все кроме Иры, Маши и Миши
ира: завтрак 570₽, на Марию, Мишу, Василия
"""

# Как человека могут написать в журнале (ключ — в нижнем регистре)
# → кто это на самом деле.
ALIASES = {
    "василий": "Василий", "вася": "Василий", "василия": "Василий",
    "васю": "Василий", "васи": "Василий", "vasya": "Василий",
    "ирина": "Ирина", "ира": "Ирина", "ирину": "Ирина", "иру": "Ирина",
    "ирины": "Ирина", "иры": "Ирина", "ira": "Ирина",
    "мария": "Мария", "маша": "Мария", "марию": "Мария", "машу": "Мария",
    "марии": "Мария", "маши": "Мария", "masha": "Мария",
    "михаил": "Михаил", "миша": "Михаил", "михаила": "Михаил",
    "мишу": "Михаил", "миши": "Михаил", "misha": "Михаил",
    "пётр": "Пётр", "петр": "Пётр", "петя": "Пётр", "петра": "Пётр",
    "петю": "Пётр", "пети": "Пётр", "petya": "Пётр"
}
# === КОНЕЦ ВАРИАНТА ===

# Программа ничего не спрашивает у пользователя — она берёт журнал из блока варианта и выдаёт:
# 1. **Баланс каждого**: сколько он заплатил минус сколько должен был. Плюс — ему должны, минус — должен он. (Словарь.)
# 2. **Кто ни разу не платил** и **кто участвовал во всех тратах**. (Множества и операции над ними.)
# 3. **Список переводов** «кто → кому → сколько», чтобы все рассчитались. 
#      Отсортированный, чтобы было удобно читать. (Кортежи и сортировка.) Обязательно: после этих переводов у каждого баланс ровно ноль, до копейки, 
#      а переводов **не больше, чем участников минус один**. Искать абсолютный минимум не нужно: в общем виде это настолько трудная задача, 
#      что о ней пишут научные статьи. Хватит того, чтобы никто не переводил деньги по кругу.

ALL = set(ALIASES.values())

balances = {name: 0 for name in ALL}
paid_once = set()
participated = []
seen_lines = set()

for line in LOG.split("\n"):
    line = line.strip()
    if not line:
        continue

    norm = line.lower()
    for junk in ("₽", "руб", "р.", "р "):
        norm = norm.replace(junk, " ")
    norm = " ".join(norm.split())
    if norm in seen_lines:
        continue
    seen_lines.add(norm)

    elems = line.split()

    payer_key = elems[0].lower().strip(".,:;!?—–-")
    if payer_key not in ALIASES:
        payer_key = next((e.lower().strip(".,:;!?—–-")
                          for e in elems if e.lower().strip(".,:;!?—–-") in ALIASES), None)
    payer = ALIASES.get(payer_key, "неизвестный")
    paid_once.add(payer)

    num_chunks = []
    for elem in elems[1:]:
        cleaned = "".join(ch for ch in elem if ch.isdigit() or ch in ".,")
        if cleaned:
            num_chunks.append(cleaned)

    money_str = ""
    decimal_part = False

    for i, elem in enumerate(elems[1:]):
        for ch in elem:
            if ch.isdigit():
                money_str += ch
            elif ch in ".," and money_str and not decimal_part:
                money_str += "."
                decimal_part = True

        # Продолжаем сбор цифр, пока не закончилась сумма.
        if money_str and (
            i + 2 >= len(elems)
            or not elems[i + 2][0].isdigit()
        ):
            break

    if not money_str:
        raise ValueError(f"Не удалось найти сумму: {line}")

    money_cents = int(float(money_str) * 100 + 0.5)

    lower_elems = [e.lower().strip(".,:;!?—–-") for e in elems[1:]]
    participants = set()
    negate = False
    for w in lower_elems:
        if w in ("кроме", "без"):
            negate = True
            continue
        if w in ("все", "всех", "всем", "всеми"):
            participants |= ALL
        elif w in ALIASES:
            if negate:
                participants.discard(ALIASES[w])
            else:
                participants.add(ALIASES[w])

    participated.append(participants)

    n = len(participants)
    base, rem = divmod(money_cents, n)
    ordered = sorted(participants)
    for k, person in enumerate(ordered):
        share = base + (1 if k < rem else 0)
        balances[person] -= share
    balances[payer] += money_cents


# ---------- 1 ----------
print("=== 1. Баланс каждого (руб.) ===")
for name in sorted(balances):
    print(f"  {name:10s}: {balances[name] / 100:+.2f}")
print(f"  {'Сумма':10s}: {sum(balances.values()) / 100:+.2f}")


# ---------- 2 ----------
never_paid = ALL - paid_once
all_trips = set.intersection(*participated) if participated else set()
print("\n=== 2. Множества ===")
print(f"  Ни разу не платил: {sorted(never_paid) or '—'}")
print(f"  Участвовал во всех тратах: {sorted(all_trips) or '—'}")


# ---------- 3 ----------
debtors  = [[n, -c] for n, c in balances.items() if c < 0]
creditors = [[n,  c] for n, c in balances.items() if c > 0]
debtors.sort(key=lambda x: -x[1])
creditors.sort(key=lambda x: -x[1])

transfers = []
i = j = 0
while i < len(debtors) and j < len(creditors):
    d_name, d_amt = debtors[i]
    c_name, c_amt = creditors[j]
    pay = min(d_amt, c_amt)
    if pay > 0:
        transfers.append((d_name, c_name, pay))
    debtors[i][1]   -= pay
    creditors[j][1] -= pay
    if debtors[i][1]   == 0: i += 1
    if creditors[j][1] == 0: j += 1

transfers.sort(key=lambda t: (t[0], t[1], t[2]))

print("\n=== 3. Переводы ===")
for d, c, cents in transfers:
    print(f"  {d} → {c}: {cents / 100:.2f} ₽")
print(f"  Всего переводов: {len(transfers)}")
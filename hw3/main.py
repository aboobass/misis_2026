# === ВАРИАНТ ===
# ДЗ3 · вариант для: aboobass
# Логи — в папке hw3/logs/ (их создал hw_variant.py). Файл <сервер>.log пишет сервер <сервер>.
# SERVER_TIMEZONES: сервер -> часовой пояс, где он стоит (имя для zoneinfo.ZoneInfo).
# Время в строке без пояса (без Z и без +03:00) — местное время сервера в этом поясе.
SERVER_TIMEZONES = {
    "cache": "Europe/Madrid",
    "db": "Europe/Athens",
    "orders": "UTC",
    "search": "Asia/Vladivostok",
}
# === КОНЕЦ ВАРИАНТА ===


import json
import re
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
BASE = Path(__file__).resolve().parent
LOGS_DIR = BASE / "logs"
MSK = ZoneInfo("Europe/Moscow")


def read_log_file(path: Path) -> str:
    """Читает файл, перебирая кодировки. utf-8-sig первым — чтобы съесть BOM."""
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "cp1251"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    # сюда не попадём: cp1251 декодирует почти всё
    raise ValueError(f"не удалось определить кодировку файла {path.name}")


def parse_line(line: str, server: str, prev_naive: datetime | None,
               fold: int) -> tuple[datetime, str, str, int]:
    """
    Разбирает одну строку лога.
    Возвращает (aware_datetime, level, message, new_fold).
    Бросает ValueError с понятной причиной на битой строке.
    """
    parts = line.split(" | ", maxsplit=2)
    if len(parts) != 3:
        raise ValueError("ожидалось 3 части, разделённые ' | '")

    time_str, level, message = parts
    time_str = time_str.strip()
    level = level.strip()
    message = message.strip()

    if not time_str:
        raise ValueError("пустое время")
    if level not in LEVELS:
        raise ValueError(f"неизвестный уровень '{level}'")
    if not message:
        raise ValueError("пустое сообщение")

    # --- время ---
    # Python 3.10 не понимает 'Z' в fromisoformat — заменяем на +00:00
    ts = time_str
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"

    try:
        dt = datetime.fromisoformat(ts)
    except ValueError as e:
        raise ValueError(f"некорректное время '{time_str}': {e}")

    if dt.tzinfo is None:
        # локальное время сервера — с учётом fold
        tz = ZoneInfo(SERVER_TIMEZONES[server])
        naive = dt
        # определяем fold: если naive-время меньше предыдущего — начался второй проход
        new_fold = fold
        if prev_naive is not None and naive < prev_naive:
            new_fold = 1
        dt = naive.replace(tzinfo=tz, fold=new_fold)
        return dt, level, message, new_fold
    else:
        return dt, level, message, fold


def main() -> None:
    # 1. Уровни
    levels = {lvl: 0 for lvl in LEVELS}
    # 2. Ошибки по часам МСК
    errors_by_hour = {f"{h:02d}": 0 for h in range(24)}
    # 3. Топ ошибок
    error_templates: dict[str, int] = {}
    # 4. Самый длинный промежуток
    all_times: list[datetime] = []
    # 5. Битые строки
    bad_lines: list[dict] = []

    for log_path in sorted(LOGS_DIR.glob("*.log")):
        server = log_path.stem
        try:
            text = read_log_file(log_path)
        except ValueError as e:
            # весь файл не прочитался — фиксируем как одну «битую строку»
            print(f"{log_path.name}: {e}")
            bad_lines.append({"file": log_path.name, "line_no": 1, "reason": str(e)})
            continue

        prev_naive: datetime | None = None
        fold = 0

        for line_no, raw_line in enumerate(text.split("\n"), start=1):
            line = raw_line.strip()
            if not line:
                continue

            # для отслеживания fold нужен «сырой» naive-таймстамп до локализации;
            # проще: вытащим его из parse_line наружу через отдельный расчёт
            # но мы уже внутри parse_line решаем fold — сохраним naive здесь:
            try:
                # вытащим naive для сравнения — грубо, но работает:
                time_str = line.split(" | ", maxsplit=2)[0].strip()
                ts = time_str[:-1] + "+00:00" if time_str.endswith("Z") else time_str
                try:
                    parsed = datetime.fromisoformat(ts)
                except ValueError:
                    parsed = None
                naive_now = parsed.replace(tzinfo=None) if parsed is not None and parsed.tzinfo is None else None

                dt, level, message, fold = parse_line(line, server, prev_naive, fold)

                if naive_now is not None:
                    prev_naive = naive_now
            except ValueError as e:
                print(f"{log_path.name}:{line_no} — {e}")
                bad_lines.append({
                    "file": log_path.name,
                    "line_no": line_no,
                    "reason": str(e),
                })
                continue

            levels[level] += 1
            all_times.append(dt.astimezone(MSK))

            if level == "ERROR":
                msk_hour = dt.astimezone(MSK).hour
                errors_by_hour[f"{msk_hour:02d}"] += 1

                template = re.sub(r"\d+", "<N>", message)
                error_templates[template] = error_templates.get(template, 0) + 1

    # --- 3. Топ-5 ---
    top_errors = sorted(error_templates.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
    top_errors = [[t, c] for t, c in top_errors]

    # --- 4. Самый длинный промежуток ---
    longest_gap = {"start": "", "end": "", "seconds": 0}
    if len(all_times) >= 2:
        all_times.sort()
        best = None
        for prev, cur in zip(all_times, all_times[1:]):
            delta = (cur - prev).total_seconds()
            if best is None or delta > best[0]:
                best = (delta, prev, cur)
        if best is not None and best[0] > 0:
            delta, prev, cur = best
            longest_gap = {
                "start": prev.astimezone(MSK).isoformat(),
                "end": cur.astimezone(MSK).isoformat(),
                "seconds": int(delta),
            }

    report = {
        "levels": levels,
        "errors_by_hour_msk": errors_by_hour,
        "top_errors": top_errors,
        "longest_gap": longest_gap,
        "bad_lines": bad_lines,
    }

    # --- запись JSON ---
    (BASE / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # --- запись TXT ---
    lines_out = []
    lines_out.append("=== ОТЧЁТ ОБ ИНЦИДЕНТЕ ===\n")

    lines_out.append("Уровни логов:")
    for lvl in LEVELS:
        lines_out.append(f"  {lvl:9s}: {levels[lvl]}")

    lines_out.append("\nОшибки (ERROR) по часам МСК:")
    for h in range(24):
        key = f"{h:02d}"
        if errors_by_hour[key]:
            lines_out.append(f"  {key}:00 — {errors_by_hour[key]}")

    lines_out.append("\nТоп ошибок:")
    if top_errors:
        for tpl, cnt in top_errors:
            lines_out.append(f"  {cnt:4d}× {tpl}")
    else:
        lines_out.append("  (ошибок нет)")

    lines_out.append("\nСамый длинный простой:")
    if longest_gap["seconds"] > 0:
        lines_out.append(f"  с {longest_gap['start']}")
        lines_out.append(f"  по {longest_gap['end']}")
        lines_out.append(f"  длительность: {longest_gap['seconds']} сек")
    else:
        lines_out.append("  (недостаточно данных)")

    lines_out.append(f"\nБитых строк: {len(bad_lines)}")
    for b in bad_lines:
        lines_out.append(f"  {b['file']}:{b['line_no']} — {b['reason']}")

    (BASE / "report.txt").write_text("\n".join(lines_out) + "\n", encoding="utf-8")

    print("Готово: report.json, report.txt")


if __name__ == "__main__":
    main()
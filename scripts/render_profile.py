from datetime import date, timedelta
from html import escape

from drawing import Canvas, DARK, LIGHT, ROOT
from github_stats import DAY, LOGIN, fetch_profile


MONTHS = ("янв", "фев", "мар", "апр", "май", "июн", "июл", "авг", "сен", "окт", "ноя", "дек")
MONTH_GENITIVE = ("января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа",
                  "сентября", "октября", "ноября", "декабря")
WEEKDAYS = ("Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс")
HEAT_LABELS = ("0", "1–2", "3–5", "6–9", "10+")


def number(value):
    return f"{value:,}".replace(",", " ")


def plural(n, one, few, many):
    if 11 <= n % 100 <= 14:
        return many
    if n % 10 == 1:
        return one
    return few if 2 <= n % 10 <= 4 else many


def contributions(n):
    return plural(n, "вклад", "вклада", "вкладов")


def duration(n):
    return f'{number(n)} {plural(n, "день", "дня", "дней")}'


def format_date(day, year=False):
    text = f"{day.day} {MONTH_GENITIVE[day.month-1]}"
    return f"{text} {day.year} года" if year else text


def month_start(day, offset=0):
    year, month = divmod(day.year*12 + day.month-1 + offset, 12)
    return date(year, month+1, 1)


def heat_level(n):
    return int(n > 0) + int(n >= 3) + int(n >= 6) + int(n >= 10)


def grid(canvas, palette, profile, first, end, y, mobile):
    monday = first - timedelta(days=first.weekday())
    weeks = (end - monday).days // 7 + 1
    margin, x = (14, 45) if mobile else (18, 59)
    column = (canvas.w - x - margin) / weeks
    row = 27 if mobile else 30
    for i, weekday in enumerate(WEEKDAYS):
        canvas.text(margin, y+i*row+(row-3)/2, weekday, 14.5 if mobile else 16,
                    palette.secondary, anchor="lm")
    label = first
    while label <= end:
        week = (label-monday).days // 7
        canvas.text(x+week*column, y-23, MONTHS[label.month-1].capitalize(), 16, palette.secondary)
        label = month_start(label, 1)

    day = first
    while day <= min(profile.today, end):
        n = profile.days.get(day, 0)
        fill, ink = palette.heat[heat_level(n)]
        xx = x + (day-monday).days//7 * column
        yy = y + day.weekday()*row
        cw, ch = column-3, row-3
        canvas.rect((xx, yy, xx+cw, yy+ch), fill)
        size = min(17, (cw-3)/(0.61*len(str(n))))
        canvas.text(xx+cw/2, yy+ch/2, str(n), size, ink, anchor="mm")
        day += DAY


def activity(profile, first, mobile, theme, palette):
    w, h = (400, 712) if mobile else (1120, 292)
    canvas = Canvas(w, h, palette.paper)
    if mobile:
        for i in range(3):
            start = month_start(first, i*2)
            grid(canvas, palette, profile, start, month_start(start, 2)-DAY, 35+i*224, True)
    else:
        grid(canvas, palette, profile, first, month_start(first, 6)-DAY, 41, False)
    x, y = (15, 688) if mobile else (59, 270)
    for label, (fill, _) in zip(HEAT_LABELS, palette.heat):
        canvas.rect((x, y-7, x+14, y+7), fill)
        canvas.text(x+20, y, label, 15, palette.secondary, anchor="lm")
        x += 65
    canvas.save(f"calendar-{'mobile-' if mobile else ''}{theme}.png")


def calendar_picture(alt):
    base = f"https://raw.githubusercontent.com/{LOGIN}/{LOGIN}/main/assets/calendar-"
    return (
        '<picture>\n'
        f'  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="{base}mobile-dark.png">\n'
        f'  <source media="(max-width: 900px)" srcset="{base}mobile-light.png">\n'
        f'  <source media="(prefers-color-scheme: dark)" srcset="{base}dark.png">\n'
        f'  <img src="{base}light.png" width="100%" alt="{escape(alt, quote=True)}">\n'
        '</picture>'
    )


def render(profile):
    year_start = profile.today - 364*DAY
    first = month_start(profile.today, -5)
    year_total = sum(n for d, n in profile.days.items() if d >= year_start)
    monthly = [0]*6
    for day, count in profile.days.items():
        if day >= first:
            monthly[(day.year-first.year)*12+day.month-first.month] += count
    six_total = sum(monthly)
    for theme, palette in (("light", LIGHT), ("dark", DARK)):
        for mobile in (False, True):
            activity(profile, first, mobile, theme, palette)

    current, since, longest = profile.streaks()
    series = duration(current) + (f", с {format_date(since, since.year != profile.today.year)}" if since else "")
    total = sum(profile.days.values())
    repo_word = plural(profile.repositories, "открытый репозиторий", "открытых репозитория", "открытых репозиториев")
    summary = (f"**{number(year_total)} {contributions(year_total)}** за последние 365 дней · "
               f"**{number(profile.repositories)}** {repo_word}")
    period = f"с {format_date(first, first.year != profile.today.year)} по {format_date(profile.today, True)}"
    months = ", ".join(f"{MONTHS[month_start(first, i).month-1]} — {n}" for i, n in enumerate(monthly))
    chart = calendar_picture(f"Числа в ячейках показывают вклады за день. По месяцам {months}.")
    rows = (
        ("Текущая серия", series), ("Самая длинная серия", duration(longest)),
        (f"Вклады с {profile.joined.year} года", number(total)), ("Звёзды в репозиториях", number(profile.stars)),
        ("Скачивания файлов релизов", number(profile.downloads)),
    )
    table = "\n".join(["| Показатель | Значение |", "| --- | ---: |", *(f"| {k} | {v} |" for k, v in rows)])
    begin, end = "<!-- profile-stats:start -->", "<!-- profile-stats:end -->"
    block = "\n\n".join((begin, summary, "<details>\n<summary>Календарь и подробная статистика</summary>",
                          f"**{number(six_total)} {contributions(six_total)}** {period}.", chart, table,
                          "</details>", end))
    readme = ROOT / "README.md"
    content = readme.read_text()
    if content.count(begin) != 1 or content.count(end) != 1 or content.index(begin) > content.index(end):
        raise ValueError("Expected one statistics block in README.md")
    prefix, rest = content.split(begin)
    _, suffix = rest.split(end)
    readme.write_text(prefix + block + suffix)


if __name__ == "__main__":
    render(fetch_profile())

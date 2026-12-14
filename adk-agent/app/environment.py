"""Середовище агента: перевірені відомості про коди стану HTTP.

Детермінований код без LLM: на однаковий вхід функції завжди дають
однаковий результат.

Джерело фактів: RFC 9110 «HTTP Semantics» (IETF, червень 2022, STD 97),
розділ 15 «Status Codes»: 200 - п. 15.3.1, 201 - п. 15.3.2,
204 - п. 15.3.5, 301 - п. 15.4.2, 304 - п. 15.4.5, 400 - п. 15.5.1,
401 - п. 15.5.2, 403 - п. 15.5.4, 404 - п. 15.5.5, 503 - п. 15.6.4.
https://www.rfc-editor.org/rfc/rfc9110.html
"""

import re

HTTP_STATUSES: dict[str, str] = {
    "200": (
        "200 OK (2xx, успіх): запит виконано успішно. Вміст відповіді "
        "залежить від методу: для GET - подання цільового ресурсу, для POST - "
        "стан або результат виконаної дії."
    ),
    "201": (
        "201 Created (2xx, успіх): запит виконано, і в результаті створено "
        "один або кілька нових ресурсів. Створений ресурс ідентифікує поле "
        "заголовка Location, а за його відсутності - цільовий URI запиту."
    ),
    "204": (
        "204 No Content (2xx, успіх): сервер успішно виконав запит, і "
        "додаткового вмісту для надсилання немає. Відповідь 204 не може "
        "містити вмісту і закінчується на секції заголовків."
    ),
    "301": (
        "301 Moved Permanently (3xx, перенаправлення): цільовому ресурсу "
        "призначено новий постійний URI. Сервер має надіслати його в полі "
        "Location; клієнт може змінити метод POST на GET у наступному запиті."
    ),
    "304": (
        "304 Not Modified (3xx, перенаправлення): відповідь на умовний запит "
        "GET або HEAD, умова якого виявилася хибною, тобто в клієнта вже є "
        "актуальна збережена копія. Відповідь 304 не може містити вмісту."
    ),
    "400": (
        "400 Bad Request (4xx, помилка клієнта): сервер не може або не буде "
        "обробляти запит через помилку на боці клієнта, наприклад "
        "некоректний синтаксис або неправильне формування повідомлення."
    ),
    "401": (
        "401 Unauthorized (4xx, помилка клієнта): запит не застосовано, бо "
        "в ньому немає дійсних облікових даних автентифікації для цільового "
        "ресурсу. Сервер зобов'язаний надіслати поле WWW-Authenticate."
    ),
    "403": (
        "403 Forbidden (4xx, помилка клієнта): сервер зрозумів запит, але "
        "відмовляється його виконати. Якщо облікові дані було надано і їх "
        "визнано недостатніми, клієнт не повинен повторювати запит із тими "
        "самими даними."
    ),
    "404": (
        "404 Not Found (4xx, помилка клієнта): сервер не знайшов поточного "
        "подання цільового ресурсу або не бажає розкривати, що воно існує. "
        "Якщо відсутність ресурсу постійна, краще використати 410 Gone."
    ),
    "503": (
        "503 Service Unavailable (5xx, помилка сервера): сервер тимчасово не "
        "може обробити запит через перевантаження або планове обслуговування. "
        "Сервер може надіслати поле Retry-After з часом очікування."
    ),
}

NOT_FOUND = "NOT_FOUND"


def normalize_code(code: str) -> str:
    """Зводить '404', 'HTTP 404', ' 404 Not Found ' до ключа '404'."""
    text = str(code).strip().lower()
    match = re.search(r"\b\d{3}\b", text)
    return match.group(0) if match else text


def lookup_http_status(code: str) -> str:
    """Return verified information about one HTTP status code.

    Use it when the user asks about a specific HTTP status code such as
    200, 201, 204, 301, 304, 400, 401, 403, 404 or 503. Call it once per
    code; to compare several codes, call it for each code separately.

    Args:
        code: three-digit HTTP status code, for example "404" or "401".

    Returns:
        "<code>: <description>" or a line starting with NOT_FOUND.
    """
    key = normalize_code(code)
    if key not in HTTP_STATUSES:
        return f"{NOT_FOUND}: no verified information about '{code}'."
    return f"{key}: {HTTP_STATUSES[key]}"


STATUS_CLASSES: dict[str, str] = {
    "1": "1xx (інформаційні)",
    "2": "2xx (успіх)",
    "3": "3xx (перенаправлення)",
    "4": "4xx (помилка клієнта)",
    "5": "5xx (помилка сервера)",
}


def list_status_class(status_class: str) -> str:
    """Return the HTTP status codes of one class that the reference knows.

    Use it when the user asks which codes belong to a class (for example
    "4xx" or "client errors") or which codes are available in the reference.
    It returns only code numbers and names; for the meaning of a specific
    code call lookup_http_status.

    Args:
        status_class: class of HTTP status codes, for example "4xx" or "2xx".

    Returns:
        "<class>: <code> <name>; ..." or a line starting with NOT_FOUND.
    """
    text = str(status_class).strip().lower().replace(" ", "")
    match = re.fullmatch(r"([1-5])(xx|\d\d)?", text)
    if not match:
        return f"{NOT_FOUND}: unknown status class '{status_class}'."
    digit = match.group(1)
    codes = sorted(code for code in HTTP_STATUSES if code.startswith(digit))
    if not codes:
        return f"{NOT_FOUND}: no verified codes of class {digit}xx in the reference."
    names = "; ".join(HTTP_STATUSES[code].split(" (")[0] for code in codes)
    return f"{STATUS_CLASSES[digit]}: {names}."


def list_http_statuses() -> str:
    """Return all HTTP status codes known to the environment."""
    return ", ".join(sorted(HTTP_STATUSES))

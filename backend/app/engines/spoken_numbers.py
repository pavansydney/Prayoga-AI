"""Read numbers from typed or transcribed answers in English, Telugu and Hindi.

"నూట ఇరవై ఐదు", "एक सौ पच्चीस" and "one hundred and twenty five" all give 125. The caller asks for
clarification when the text holds no number or more than one.
"""

import re
import unicodedata

EN = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20, "thirty": 30,
    "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
}
TE = {
    "సున్నా": 0, "ఒకటి": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5, "అయిదు": 5, "ఆరు": 6,
    "ఏడు": 7, "ఎనిమిది": 8, "తొమ్మిది": 9, "పది": 10, "పదకొండు": 11, "పన్నెండు": 12, "పదమూడు": 13,
    "పద్నాలుగు": 14, "పధ్నాలుగు": 14, "పదునాలుగు": 14, "పదిహేను": 15, "పదహారు": 16, "పదిహేడు": 17,
    "పద్దెనిమిది": 18, "పంతొమ్మిది": 19, "పందొమ్మిది": 19, "ఇరవై": 20, "ముప్పై": 30, "ముప్ఫై": 30,
    "నలభై": 40, "యాభై": 50, "ఏభై": 50, "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80, "తొంభై": 90,
}
HI_WORDS = (
    "शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस "
    "बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस "
    "पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस "
    "सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ "
    "बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर "
    "छिहत्तर सतहत्तर अठहत्तर उनासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी "
    "नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे"
).split()
HI = {word: value for value, word in enumerate(HI_WORDS)} | {
    "पाँच": 5, "छः": 6, "छे": 6, "पन्द्रह": 15, "डेढ़": 1.5, "ढाई": 2.5,
}
SMALL = EN | TE | HI
HUNDRED = {"hundred", "వంద", "వందల", "వందలు", "నూరు", "నూట", "నూటా", "सौ"}
LARGE = {"thousand": 1000, "వెయ్యి": 1000, "వేయి": 1000, "వేల": 1000, "వేలు": 1000, "हज़ार": 1000,
         "हजार": 1000, "lakh": 100000, "లక్ష": 100000, "लाख": 100000}
ONE_BEFORE_SCALE = {"a", "ఒక"}
POINT = {"point", "పాయింట్", "పాయింటు", "దశాంశం", "पॉइंट", "प्वाइंट", "दशमलव"}
TELUGU_SUFFIXES = ("ే", "ని", "కి", "ా", "ు", "అని", "యే")
WORDS = sorted(set(SMALL) | HUNDRED | set(LARGE) | POINT, key=len, reverse=True)
DIGITS = re.compile(r"^\d+(?:\.\d+)?$")


def _normalize(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in text)
    text = re.sub(r"(?<=\d),(?=\d)", "", text.lower())
    text = text.replace("₹", " ").replace("%", " ").replace("-", " ")
    return re.sub(r"(?<!\d)\.|\.(?!\d)|[,!?;:\"'()।=]", " ", text)


def _split_telugu(token: str) -> list[str]:
    """Split joined or suffixed Telugu number words such as ఇరవైఐదు or ఎనభైని."""
    if not any("\u0c00" <= c <= "\u0c7f" for c in token) or token in SMALL or token in HUNDRED:
        return [token]
    parts, rest = [], token
    while rest:
        word = next((w for w in WORDS if rest.startswith(w)), None)
        if word is None:
            return parts if parts and rest in TELUGU_SUFFIXES else [token]
        parts.append(word)
        rest = rest[len(word) :]
    return parts


def _tokens(text: str) -> list[str]:
    return [part for token in _normalize(text).split() for part in _split_telugu(token)]


def _can_add(current: float, value: float) -> bool:
    if current >= 100:
        return value < 100 and current % 100 == 0 or (current % 100 >= 20 and current % 10 == 0 and value < 10)
    return current >= 20 and current % 10 == 0 and value < 10


def extract_numbers(text: str) -> list[float]:
    # Studio tasks have positive domains. Reject negative input before stripping punctuation.
    if re.search(r"[-−–]\s*(?:₹\s*)?[\d.]|\b(?:minus|negative)\b|మైనస్|माइनस|ऋण", text, re.I):
        return []
    tokens = _tokens(text)
    numbers: list[float] = []
    total, current, active, decimals = 0.0, 0.0, False, None

    def flush():
        nonlocal total, current, active, decimals
        if active:
            value = total + current
            if decimals:
                value += float(f"0.{decimals}")
            numbers.append(value)
        total, current, active, decimals = 0.0, 0.0, False, None

    for index, token in enumerate(tokens):
        following = tokens[index + 1] if index + 1 < len(tokens) else ""
        if decimals is not None:
            digit = SMALL.get(token, float(token) if DIGITS.match(token) else None)
            if digit is not None and digit == int(digit) and digit < 100:
                decimals += str(int(digit))
                continue
            flush()
        if DIGITS.match(token):
            flush()
            current, active = float(token), True
        elif token in SMALL:
            value = SMALL[token]
            # "two thousand five": nothing below the thousand yet, so keep building the same number.
            if active and ((not current and total) or _can_add(current, value)):
                current += value
            else:
                flush()
                current, active = float(value), True
        elif token in HUNDRED:
            current, active = (current or 1) * 100 if current < 100 else current + 100, True
        elif token in LARGE:
            total, current, active = total + (current or 1) * LARGE[token], 0.0, True
        elif token in POINT and active:
            decimals = ""
        elif token in ONE_BEFORE_SCALE and (following in HUNDRED or following in LARGE):
            flush()
            current, active = 1.0, True
        elif token == "and" and active and current >= 100:
            continue
        else:
            flush()
    flush()
    return numbers


def single_number(text: str) -> float | None:
    """The one number in the text, or None when there is none or the answer is ambiguous."""
    distinct = set(extract_numbers(text))
    return distinct.pop() if len(distinct) == 1 else None

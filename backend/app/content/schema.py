"""Learning content schemas. Numeric answers are computed from named formulas, never typed by hand."""

from typing import Literal

from pydantic import BaseModel, model_validator

LANGUAGES = ("en-IN", "te-IN", "hi-IN")
Language = Literal["en-IN", "te-IN", "hi-IN"]
ContextType = Literal["academic", "familiar", "unfamiliar"]
AnswerType = Literal["mcq", "numeric", "slider", "prediction"]
Subject = Literal["mathematics", "physics", "science"]
Interest = Literal[
    "cricket", "science", "space", "cooking", "automobiles", "technology",
    "nature", "shopping", "sports", "art", "mathematics",
]


class Text(BaseModel):
    en: str
    te: str
    hi: str

    def get(self, language: str) -> str:
        return getattr(self, language.split("-")[0])


def T(en: str, te: str, hi: str) -> Text:
    return Text(en=en, te=te, hi=hi)


def same(value: str) -> Text:
    """Language-neutral text such as numbers or units."""
    return Text(en=value, te=value, hi=value)


def overs_to_balls(overs: float) -> int:
    """Cricket notation: 12.3 overs is 12 overs and 3 balls, not 12.3 overs."""
    whole = int(overs)
    balls = round((overs - whole) * 10)
    if overs < 0 or balls > 5 or abs(overs * 10 - round(overs * 10)) > 1e-9:
        raise ValueError(f"{overs} is not a valid number of overs")
    return whole * 6 + balls


FORMULAS = {
    "quotient": lambda a, b: a / b,
    "percent_rate": lambda part, whole: part * 100 / whole,
    "run_rate_overs": lambda runs, overs: runs * 6 / overs_to_balls(overs),
    "scale": lambda base_a, base_b, new_a: base_b * new_a / base_a,
    "fraction_of": lambda numerator, denominator, total: total * numerator / denominator,
    "average": lambda *values: sum(values) / len(values),
    "difference": lambda larger, smaller: larger - smaller,
    "discounted": lambda price, percent: price - price * percent / 100,
    "percentage_change": lambda old, new: (new - old) * 100 / old,
    "litres_to_ml": lambda litres: litres * 1000,
    "midpoint": lambda start, end: (start + end) / 2,
    "unit_price": lambda price, qty, per: price / qty * per,
    "percent_of": lambda pct, whole: whole * pct / 100,
    "successive_discount": lambda price, d1, d2: price * (1 - d1 / 100) * (1 - d2 / 100),
    "successive_use": lambda total, u1, u2: total * (1 - u1 / 100) * (1 - u2 / 100),
    "product": lambda a, b: a * b,
    "minutes_for": lambda km, kmph: km / kmph * 60,
    "hypotenuse": lambda a, b: (a**2 + b**2) ** 0.5,
    "shortcut": lambda a, b: a + b - (a**2 + b**2) ** 0.5,
    "circle_area_22_7": lambda r: 22 / 7 * r * r,
    "area_ratio": lambda r1, r2: (r1 / r2) ** 2,
    "events_in": lambda count, window, duration: count / window * duration,
    "energy_kwh": lambda watts, hours: watts * hours / 1000,
    "hours_for_kwh": lambda watts, kwh: kwh * 1000 / watts,
    "bulbs_cost": lambda bulbs, watts, hours, days, rate: bulbs * watts * hours * days / 1000 * rate,
}


class Calculation(BaseModel):
    formula: str
    args: tuple[float, ...]

    def value(self) -> float:
        return round(FORMULAS[self.formula](*self.args), 4)


class Option(BaseModel):
    id: str
    text: Text


class Misconception(BaseModel):
    """Feedback for a specific wrong answer: an option id, or a numeric value in the answer's unit."""

    match: str | float
    code: str
    feedback: Text


class Reasoning(BaseModel):
    question: Text
    options: list[Option]
    correct: str

    @model_validator(mode="after")
    def check_correct_option(self):
        if self.correct not in {o.id for o in self.options}:
            raise ValueError("reasoning.correct must be one of the option ids")
        return self


class Slider(BaseModel):
    min: float
    max: float
    step: float
    start: float


class Challenge(BaseModel):
    id: str
    concept_id: str
    context_type: ContextType
    answer_type: AnswerType
    difficulty: Literal[1, 2, 3]
    min_grade: int = 5
    minutes: int = 2
    interests: list[Interest]
    title: Text
    context: Text
    question: Text
    options: list[Option] = []
    correct_option: str | None = None
    calculation: Calculation | None = None
    tolerance: float = 0.01
    unit: str | None = None
    unit_choices: list[str] = []
    slider: Slider | None = None
    hints: list[Text]
    explanation: Text
    misconceptions: list[Misconception] = []
    reasoning: Reasoning | None = None

    @model_validator(mode="after")
    def check_answer_key(self):
        if self.answer_type in ("mcq", "prediction"):
            if self.correct_option not in {o.id for o in self.options}:
                raise ValueError(f"{self.id}: correct_option must be one of the option ids")
        else:
            if self.calculation is None:
                raise ValueError(f"{self.id}: numeric and slider challenges need a calculation")
        if self.answer_type == "slider":
            if self.slider is None:
                raise ValueError(f"{self.id}: slider bounds are required")
            if not self.slider.min <= self.calculation.value() <= self.slider.max:
                raise ValueError(f"{self.id}: answer is outside the slider range")
        if self.unit_choices and self.unit not in self.unit_choices:
            raise ValueError(f"{self.id}: unit must be one of unit_choices")
        if not self.hints:
            raise ValueError(f"{self.id}: at least one hint is required")
        return self


class Concept(BaseModel):
    id: str
    subject: Subject
    name: Text
    learning_objective: Text
    real_world: Text
    related: list[str]


class DemoObject(BaseModel):
    id: str
    name: Text
    keywords: list[str]
    concept_ids: list[str]
    challenge_id: str
    notice: Text


class MissionField(BaseModel):
    id: str
    kind: Literal["number", "text", "choice"]
    label: Text
    options: list[Option] = []


class Mission(BaseModel):
    id: str
    concept_id: str
    difficulty: Literal[1, 2, 3]
    minutes: int
    title: Text
    objective: Text
    materials: list[Text]
    instructions: list[Text]
    safety: Text
    observations: Text
    submission: Text
    criteria: list[Text]
    fields: list[MissionField]
    verifier: str

"""Problem blueprints for personalized challenges.

A blueprint fixes the mathematics: formula, sensible number ranges, hints and likely mistakes.
A scene tells it in one everyday context. The server chooses numbers and computes the answer;
the language model may only retell the story, and its retelling is checked.
Template text doubles as the clearly labelled fallback when AI is unavailable.
"""

import random
from collections.abc import Callable
from dataclasses import dataclass, field

from app.content.schema import T, Text

Params = dict[str, float]


@dataclass(frozen=True)
class Mistake:
    code: str
    value: Callable[[Params], float]
    feedback: Text


@dataclass(frozen=True)
class Blueprint:
    id: str
    concept_id: str
    formula: str
    params: Callable[[random.Random, int], Params]
    expression: str
    hint1: Text
    hint2: Text
    mistakes: tuple[Mistake, ...] = ()
    min_grade: int = 5


@dataclass(frozen=True)
class Scene:
    id: str
    blueprint: str
    context: str
    title: Text
    story: Text
    question: Text
    labels: dict[str, Text]
    roles: dict[str, str]
    unit: str | None = None
    academic: bool = False
    interests: tuple[str, ...] = field(default_factory=tuple)


def pick(rng: random.Random, level: int, easy, medium, hard):
    return rng.choice((easy, medium, hard)[level - 1])


def _unit_rate(rng, level):
    per = pick(rng, level, [6, 7, 8, 9], [11, 12, 15, 25], [14, 16, 18, 35])
    count = pick(rng, level, [4, 5, 6], [8, 12], [15, 16, 24])
    return {"total": per * count, "count": count}


def _overs(rng, level):
    overs = rng.choice([9, 11, 12, 15, 19])
    rate = pick(rng, level, [6], [6, 8], [8, 10, 12])
    return {"runs": rate * (overs * 6 + 3) // 6, "overs": float(f"{overs}.3")}


def _strike(rng, level):
    balls = pick(rng, level, [20, 40, 50], [40, 60, 80], [60, 80, 120])
    rate = pick(rng, level, [50, 150], [75, 120, 125, 140], [135, 160, 175])
    return {"runs": rate * balls // 100, "balls": balls}


def _discount(rng, level):
    price = pick(rng, level, [200, 300, 500], [400, 800, 1200], [1500, 1800, 2400])
    percent = pick(rng, level, [10, 50], [20, 25, 30], [15, 35, 40])
    return {"price": price, "percent": percent}


def _percent_of(rng, level):
    percent = pick(rng, level, [10, 50], [20, 25, 40], [15, 35, 75])
    total = pick(rng, level, [60, 80, 200], [120, 160, 300], [240, 480, 640])
    return {"percent": percent, "total": total}


def _speed(rng, level):
    hours = pick(rng, level, [2], [3, 4], [5, 6])
    speed = pick(rng, level, [40, 50], [45, 60, 70], [55, 65, 85])
    return {"distance": speed * hours, "hours": hours}


def _ratio(rng, level):
    first = pick(rng, level, [2], [3], [4])
    second = first + pick(rng, level, [1, 2], [2, 4], [3, 5])
    times = pick(rng, level, [2, 3], [3, 4, 5], [5, 6, 7])
    return {"first": first, "second": second, "more": first * times}


def _fraction(rng, level):
    denominator = pick(rng, level, [4], [5, 6, 8], [8, 12])
    numerator = rng.choice([n for n in range(2, denominator) if n * 2 != denominator] or [3])
    return {"numerator": numerator, "denominator": denominator, "total": denominator * pick(rng, level, [3, 4], [5, 6], [8, 9])}


def _average(rng, level):
    mean = pick(rng, level, [20, 30], [35, 45], [48, 62])
    spread = pick(rng, level, [4, 6], [9, 12], [15, 21])
    a, b = rng.randint(1, spread), rng.randint(1, spread)
    return {"v1": mean - a, "v2": mean + a, "v3": mean + b, "v4": mean - b}


def _profit(rng, level):
    cost = pick(rng, level, [100, 200], [240, 360, 480], [650, 875, 1240])
    gain = pick(rng, level, [20, 50], [45, 60, 90], [135, 185])
    return {"selling": cost + gain, "cost": cost}


def _area(rng, level):
    width = pick(rng, level, [3, 4], [6, 7, 8], [11, 12])
    return {"length": width + pick(rng, level, [1, 2], [3, 5], [7, 9]), "width": width}


def _chance(rng, level):
    total = pick(rng, level, [10], [5, 20], [25, 40, 50])
    wanted = rng.choice([n for n in range(2, total) if (n * 100) % total == 0 and n * 100 / total != n])
    return {"wanted": wanted, "total": total}


def _litres(rng, level):
    return {"litres": pick(rng, level, [2, 3], [1.5, 2.5, 4.5], [1.25, 3.75, 6.5])}


BLUEPRINTS = [
    Blueprint(
        id="unit-rate", concept_id="unit-rates", formula="quotient", params=_unit_rate, expression="{total} ÷ {count}",
        hint1=T("Think about how much there is for just one.", "ఒక్కదానికి ఎంత వస్తుందో ఆలోచించండి.", "सोचिए कि सिर्फ़ एक के हिस्से में कितना आता है।"),
        hint2=T("Share the total equally: divide it by the number of parts.", "మొత్తాన్ని సమానంగా పంచండి: భాగాల సంఖ్యతో భాగించండి.", "कुल को बराबर बाँटें: हिस्सों की संख्या से भाग दें।"),
        mistakes=(
            Mistake("multiplied-instead", lambda p: p["total"] * p["count"], T("You multiplied. One share must be smaller than the total.", "మీరు గుణించారు. ఒక్క భాగం మొత్తం కంటే చిన్నగా ఉండాలి.", "आपने गुणा कर दिया। एक हिस्सा कुल से छोटा होगा।")),
        ),
    ),
    Blueprint(
        id="run-rate-overs", concept_id="unit-rates", formula="run_rate_overs", params=_overs, expression="{runs} ÷ ({overs} overs)",
        min_grade=7,
        hint1=T("In cricket, 0.3 overs means 3 balls, which is half an over.", "క్రికెట్‌లో 0.3 ఓవర్లు అంటే 3 బంతులు, అంటే సగం ఓవర్.", "क्रिकेट में 0.3 ओवर यानी 3 गेंदें, मतलब आधा ओवर।"),
        hint2=T("Turn the overs into a true number of overs, then share the runs.", "ఓవర్లను సరైన సంఖ్యగా మార్చి, పరుగులను పంచండి.", "ओवरों को सही संख्या में बदलें, फिर रन बाँटें।"),
    ),
    Blueprint(
        id="strike-rate", concept_id="percentages", formula="percent_rate", params=_strike, expression="{runs} × 100 ÷ {balls}",
        hint1=T("Strike rate tells how many runs would come from every hundred balls.", "స్ట్రైక్ రేట్ అంటే ప్రతి వంద బంతులకు ఎన్ని పరుగులు వస్తాయో.", "स्ट्राइक रेट बताता है कि हर सौ गेंदों पर कितने रन बनेंगे।"),
        hint2=T("Find the runs per ball, then scale up to a hundred balls.", "ఒక్కో బంతికి పరుగులు కనుగొని, వంద బంతులకు పెంచండి.", "प्रति गेंद रन निकालें, फिर सौ गेंदों तक बढ़ाएँ।"),
        mistakes=(
            Mistake("inverted-ratio", lambda p: p["balls"] * 100 / p["runs"], T("You divided balls by runs. Start with the runs.", "మీరు బంతులను పరుగులతో భాగించారు. పరుగులతో మొదలుపెట్టండి.", "आपने गेंदों को रनों से भाग दिया। रनों से शुरू करें।")),
            Mistake("forgot-hundred", lambda p: p["runs"] / p["balls"], T("That is runs per ball. Strike rate is for a hundred balls.", "అది ఒక్కో బంతికి పరుగులు. స్ట్రైక్ రేట్ వంద బంతులకు.", "यह प्रति गेंद रन हैं। स्ट्राइक रेट सौ गेंदों पर होता है।")),
        ),
    ),
    Blueprint(
        id="discount", concept_id="percentages", formula="discounted", params=_discount, expression="{price} − {price} × {percent} ÷ 100",
        hint1=T("A discount takes away a part of the price.", "తగ్గింపు ధరలో కొంత భాగాన్ని తీసివేస్తుంది.", "छूट कीमत का कुछ हिस्सा घटा देती है।"),
        hint2=T("Find the discount amount first, then subtract it from the price.", "ముందు తగ్గింపు మొత్తం కనుగొని, ధర నుండి తీసివేయండి.", "पहले छूट की रकम निकालें, फिर कीमत से घटाएँ।"),
        mistakes=(
            Mistake("answered-discount", lambda p: p["price"] * p["percent"] / 100, T("That is the discount itself. What do you still pay?", "అది తగ్గింపు మొత్తం. మీరు ఎంత చెల్లిస్తారు?", "यह तो छूट की रकम है। आप कितना चुकाएँगे?")),
            Mistake("subtracted-percent", lambda p: p["price"] - p["percent"], T("The percent is a share of the price, not rupees to subtract.", "శాతం ధరలో భాగం, తీసివేయాల్సిన రూపాయలు కాదు.", "प्रतिशत कीमत का हिस्सा है, घटाने वाले रुपये नहीं।")),
        ),
    ),
    Blueprint(
        id="percent-of", concept_id="percentages", formula="percent_of", params=_percent_of, expression="{total} × {percent} ÷ 100",
        hint1=T("Per cent means out of every hundred.", "శాతం అంటే ప్రతి వందకి.", "प्रतिशत यानी हर सौ में से।"),
        hint2=T("Take that many hundredths of the total.", "మొత్తంలో అన్ని వందవ భాగాలు తీసుకోండి.", "कुल के उतने सौवें हिस्से लीजिए।"),
    ),
    Blueprint(
        id="speed", concept_id="speed-time", formula="quotient", params=_speed, expression="{distance} ÷ {hours}",
        hint1=T("Speed is the distance covered in one hour.", "వేగం అంటే ఒక గంటలో వెళ్ళే దూరం.", "चाल यानी एक घंटे में तय की गई दूरी।"),
        hint2=T("Divide the distance by the hours.", "దూరాన్ని గంటలతో భాగించండి.", "दूरी को घंटों से भाग दें।"),
        mistakes=(Mistake("multiplied-instead", lambda p: p["distance"] * p["hours"], T("You multiplied. One hour covers less than the whole trip.", "మీరు గుణించారు. ఒక గంటలో మొత్తం ప్రయాణం కంటే తక్కువ.", "आपने गुणा कर दिया। एक घंटे में पूरी दूरी से कम तय होगी।")),),
    ),
    Blueprint(
        id="ratio", concept_id="ratios", formula="scale", params=_ratio, expression="{second} × {more} ÷ {first}",
        hint1=T("Both quantities must grow by the same number of times.", "రెండు పరిమాణాలూ ఒకే రెట్లు పెరగాలి.", "दोनों मात्राएँ बराबर गुना बढ़नी चाहिए।"),
        hint2=T("Find how many times the first quantity grew, then do the same to the second.", "మొదటిది ఎన్ని రెట్లు పెరిగిందో చూసి, రెండవదానికీ అదే చేయండి.", "देखें पहली मात्रा कितने गुना बढ़ी, दूसरी के साथ भी वही करें।"),
        mistakes=(Mistake("added-difference", lambda p: p["second"] + p["more"] - p["first"], T("You added the same amount. Ratios scale by multiplying.", "మీరు అదే మొత్తం కలిపారు. నిష్పత్తి గుణించడం ద్వారా పెరుగుతుంది.", "आपने बराबर जोड़ दिया। अनुपात गुणा से बढ़ता है।")),),
    ),
    Blueprint(
        id="fraction", concept_id="fractions", formula="fraction_of", params=_fraction, expression="{total} ÷ {denominator} × {numerator}",
        hint1=T("The bottom number says how many equal parts the whole is cut into.", "కింది సంఖ్య మొత్తాన్ని ఎన్ని సమాన భాగాలు చేయాలో చెబుతుంది.", "नीचे की संख्या बताती है कि पूरे के कितने बराबर हिस्से करें।"),
        hint2=T("Find one part first, then take as many parts as the top number.", "ముందు ఒక భాగం కనుగొని, పై సంఖ్య అన్ని భాగాలు తీసుకోండి.", "पहले एक हिस्सा निकालें, फिर ऊपर की संख्या जितने हिस्से लें।"),
    ),
    Blueprint(
        id="average", concept_id="averages", formula="average", params=_average, expression="({v1} + {v2} + {v3} + {v4}) ÷ 4",
        hint1=T("An average shares the total fairly.", "సగటు మొత్తాన్ని సమానంగా పంచుతుంది.", "औसत कुल को बराबर बाँटता है।"),
        hint2=T("Add all the values, then divide by how many there are.", "అన్ని విలువలు కలిపి, వాటి సంఖ్యతో భాగించండి.", "सभी मान जोड़ें, फिर उनकी गिनती से भाग दें।"),
        mistakes=(Mistake("forgot-divide", lambda p: p["v1"] + p["v2"] + p["v3"] + p["v4"], T("That is the total. An average shares it out.", "అది మొత్తం. సగటు దాన్ని పంచుతుంది.", "यह कुल है। औसत उसे बाँटता है।")),),
    ),
    Blueprint(
        id="profit", concept_id="profit-loss", formula="difference", params=_profit, expression="{selling} − {cost}",
        hint1=T("Profit is the extra money left after getting back what was spent.", "పెట్టిన డబ్బు తిరిగి వచ్చాక మిగిలేది లాభం.", "खर्च वापस मिलने के बाद बचा पैसा लाभ है।"),
        hint2=T("Compare the selling price with the cost price.", "అమ్మిన ధరను కొన్న ధరతో పోల్చండి.", "विक्रय मूल्य की तुलना क्रय मूल्य से करें।"),
        mistakes=(Mistake("added-prices", lambda p: p["selling"] + p["cost"], T("You added them. Profit is the difference.", "మీరు కలిపారు. లాభం అంటే తేడా.", "आपने जोड़ दिया। लाभ अंतर होता है।")),),
    ),
    Blueprint(
        id="area", concept_id="geometry", formula="product", params=_area, expression="{length} × {width}",
        hint1=T("Area counts how many one-metre squares fit inside.", "వైశాల్యం లోపల ఎన్ని ఒక మీటరు చతురస్రాలు పడతాయో లెక్కిస్తుంది.", "क्षेत्रफल बताता है कि अंदर एक-मीटर के कितने वर्ग आएँगे।"),
        hint2=T("Multiply the length by the width.", "పొడవును వెడల్పుతో గుణించండి.", "लंबाई को चौड़ाई से गुणा करें।"),
        mistakes=(Mistake("used-perimeter", lambda p: 2 * (p["length"] + p["width"]), T("That is the distance around it, not the space inside.", "అది చుట్టుకొలత, లోపలి స్థలం కాదు.", "यह चारों ओर की लंबाई है, अंदर की जगह नहीं।")),),
    ),
    Blueprint(
        id="chance", concept_id="probability", formula="percent_rate", params=_chance, expression="{wanted} × 100 ÷ {total}",
        min_grade=6,
        hint1=T("Compare the outcomes you want with all possible outcomes.", "కావలసిన ఫలితాలను అన్ని ఫలితాలతో పోల్చండి.", "चाहे गए परिणामों की तुलना सभी परिणामों से करें।"),
        hint2=T("Write it as a fraction, then turn it into a percentage.", "భిన్నంగా రాసి, శాతంగా మార్చండి.", "भिन्न के रूप में लिखें, फिर प्रतिशत में बदलें।"),
    ),
    Blueprint(
        id="litres", concept_id="unit-conversion", formula="litres_to_ml", params=_litres, expression="{litres} × 1000",
        hint1=T("One litre holds one thousand millilitres.", "ఒక లీటరులో వెయ్యి మిల్లీలీటర్లు.", "एक लीटर में एक हज़ार मिलीलीटर होते हैं।"),
        hint2=T("Multiply the litres by the millilitres in one litre.", "లీటర్లను ఒక లీటరులోని మిల్లీలీటర్లతో గుణించండి.", "लीटर को एक लीटर के मिलीलीटर से गुणा करें।"),
    ),
]


def _scene(id, blueprint, context, title, story, question, labels, roles, **extra) -> Scene:
    return Scene(id=id, blueprint=blueprint, context=context, title=title, story=story, question=question,
                 labels=labels, roles=roles, **extra)


RUNS, BALLS, OVERS = T("Runs", "పరుగులు", "रन"), T("Balls", "బంతులు", "गेंदें"), T("Overs", "ఓవర్లు", "ओवर")
PRICE = T("Price", "ధర", "कीमत")

SCENES = [
    _scene(
        "unit-rate-textbook", "unit-rate", "school",
        T("Share it equally", "సమానంగా పంచండి", "बराबर बाँटें"),
        T("A maths worksheet asks about dividing {total} into {count} equal groups.", "గణిత వర్క్‌షీట్‌లో {total} ను {count} సమాన గుంపులుగా విభజించాలి.", "गणित की वर्कशीट में {total} को {count} बराबर समूहों में बाँटना है।"),
        T("What is {total} ÷ {count}?", "{total} ÷ {count} ఎంత?", "{total} ÷ {count} कितना है?"),
        {"total": T("Total", "మొత్తం", "कुल"), "count": T("Groups", "గుంపులు", "समूह")},
        {"total": "the number being shared", "count": "the number of equal groups"},
        academic=True, interests=("mathematics",),
    ),
    _scene(
        "unit-rate-cricket", "unit-rate", "cricket",
        T("What is the run rate?", "రన్ రేట్ ఎంత?", "रन रेट क्या है?"),
        T("Your team scored {total} runs in {count} overs.", "మీ జట్టు {count} ఓవర్లలో {total} పరుగులు చేసింది.", "आपकी टीम ने {count} ओवर में {total} रन बनाए।"),
        T("How many runs did they score per over?", "ఒక్కో ఓవర్‌కు ఎన్ని పరుగులు చేశారు?", "प्रति ओवर कितने रन बने?"),
        {"total": RUNS, "count": OVERS},
        {"total": "runs scored", "count": "overs bowled"},
        interests=("cricket", "sports"),
    ),
    _scene(
        "unit-rate-shopping", "unit-rate", "shopping",
        T("Price of one pen", "ఒక పెన్ను ధర", "एक पेन की कीमत"),
        T("At the stationery shop, a box of {count} pens costs ₹{total}.", "స్టేషనరీ షాపులో {count} పెన్నుల పెట్టె ధర ₹{total}.", "स्टेशनरी की दुकान पर {count} पेन का डिब्बा ₹{total} का है।"),
        T("What does one pen cost?", "ఒక పెన్ను ధర ఎంత?", "एक पेन की कीमत कितनी है?"),
        {"total": PRICE, "count": T("Pens", "పెన్నులు", "पेन")},
        {"total": "price of the whole box in rupees", "count": "number of pens in the box"},
        unit="₹", interests=("shopping",),
    ),
    _scene(
        "unit-rate-mobile", "unit-rate", "mobile",
        T("Cost of each GB", "ఒక్కో GB ధర", "हर GB की कीमत"),
        T("A mobile data plan gives {count} GB for ₹{total}.", "ఒక మొబైల్ డేటా ప్లాన్ ₹{total} కి {count} GB ఇస్తుంది.", "एक मोबाइल डेटा प्लान ₹{total} में {count} GB देता है।"),
        T("What is the cost of 1 GB?", "1 GB ధర ఎంత?", "1 GB की कीमत कितनी है?"),
        {"total": PRICE, "count": T("Data (GB)", "డేటా (GB)", "डेटा (GB)")},
        {"total": "plan price in rupees", "count": "gigabytes of data in the plan"},
        unit="₹", interests=("technology",),
    ),
    _scene(
        "unit-rate-travel", "unit-rate", "travel",
        T("Speed on a road trip", "ప్రయాణంలో వేగం", "सफ़र की रफ़्तार"),
        T("A bus covers {total} km in {count} hours.", "ఒక బస్సు {count} గంటల్లో {total} కి.మీ. ప్రయాణించింది.", "एक बस {count} घंटे में {total} किमी चलती है।"),
        T("What is its average speed in km/h?", "సగటు వేగం గంటకు ఎన్ని కి.మీ.?", "औसत गति कितने किमी प्रति घंटा है?"),
        {"total": T("Distance (km)", "దూరం (కి.మీ.)", "दूरी (किमी)"), "count": T("Hours", "గంటలు", "घंटे")},
        {"total": "distance in kilometres", "count": "hours of travel"},
        unit="km/h", interests=("automobiles",),
    ),
    _scene(
        "overs-cricket", "run-rate-overs", "cricket",
        T("Run rate with part overs", "అసంపూర్ణ ఓవర్లతో రన్ రేట్", "अधूरे ओवर वाला रन रेट"),
        T("A team scored {runs} runs in {overs} overs.", "ఒక జట్టు {overs} ఓవర్లలో {runs} పరుగులు చేసింది.", "एक टीम ने {overs} ओवर में {runs} रन बनाए।"),
        T("What is the run rate per over?", "ఒక్కో ఓవర్‌కు రన్ రేట్ ఎంత?", "प्रति ओवर रन रेट क्या है?"),
        {"runs": RUNS, "overs": OVERS},
        {"runs": "runs scored", "overs": "overs in cricket notation"},
        interests=("cricket", "sports"),
    ),
    _scene(
        "strike-rate-cricket", "strike-rate", "cricket",
        T("The batter's strike rate", "బ్యాటర్ స్ట్రైక్ రేట్", "बल्लेबाज़ का स्ट्राइक रेट"),
        T("In a school match, a batter scored {runs} runs from {balls} balls.", "స్కూల్ మ్యాచ్‌లో ఒక బ్యాటర్ {balls} బంతుల్లో {runs} పరుగులు చేశాడు.", "स्कूल मैच में एक बल्लेबाज़ ने {balls} गेंदों पर {runs} रन बनाए।"),
        T("What is the batter's strike rate?", "బ్యాటర్ స్ట్రైక్ రేట్ ఎంత?", "बल्लेबाज़ का स्ट्राइक रेट क्या है?"),
        {"runs": RUNS, "balls": BALLS},
        {"runs": "runs scored by the batter", "balls": "balls faced by the batter"},
        interests=("cricket", "sports"),
    ),
    _scene(
        "discount-shopping", "discount", "shopping",
        T("Sale at the sports shop", "స్పోర్ట్స్ షాపులో సేల్", "खेल की दुकान में सेल"),
        T("A cricket bat costs ₹{price}. The shop gives a {percent}% discount.", "ఒక క్రికెట్ బ్యాట్ ధర ₹{price}. షాపు {percent}% తగ్గింపు ఇస్తోంది.", "एक क्रिकेट बैट ₹{price} का है। दुकान {percent}% छूट दे रही है।"),
        T("How much will you pay for the bat?", "బ్యాట్ కోసం మీరు ఎంత చెల్లిస్తారు?", "बैट के लिए आप कितना चुकाएँगे?"),
        {"price": PRICE, "percent": T("Discount %", "తగ్గింపు %", "छूट %")},
        {"price": "original price in rupees", "percent": "discount percentage"},
        unit="₹", interests=("shopping", "cricket", "sports"),
    ),
    _scene(
        "percent-of-textbook", "percent-of", "school",
        T("Percentage of a number", "సంఖ్యలో శాతం", "संख्या का प्रतिशत"),
        T("A maths worksheet asks for a percentage of a number.", "గణిత వర్క్‌షీట్‌లో ఒక సంఖ్య శాతం అడిగారు.", "गणित की वर्कशीट में एक संख्या का प्रतिशत पूछा गया है।"),
        T("What is {percent}% of {total}?", "{total} లో {percent}% ఎంత?", "{total} का {percent}% कितना है?"),
        {"percent": T("Percent", "శాతం", "प्रतिशत"), "total": T("Number", "సంఖ్య", "संख्या")},
        {"percent": "the percentage", "total": "the number we take a percentage of"},
        academic=True, interests=("mathematics",),
    ),
    _scene(
        "speed-travel", "speed", "travel",
        T("How fast was the car?", "కారు ఎంత వేగంగా వెళ్ళింది?", "कार कितनी तेज़ थी?"),
        T("A family car travels {distance} km in {hours} hours on a holiday trip.", "సెలవు ప్రయాణంలో ఒక కారు {hours} గంటల్లో {distance} km వెళ్ళింది.", "छुट्टी की यात्रा में एक कार {hours} घंटे में {distance} km चली।"),
        T("What was its average speed in km/h?", "దాని సగటు వేగం (km/h) ఎంత?", "उसकी औसत चाल (km/h) क्या थी?"),
        {"distance": T("Distance (km)", "దూరం (km)", "दूरी (km)"), "hours": T("Hours", "గంటలు", "घंटे")},
        {"distance": "distance travelled in kilometres", "hours": "time taken in hours"},
        unit="km/h", interests=("automobiles", "technology"),
    ),
    _scene(
        "speed-textbook", "speed", "school",
        T("Speed of a train", "రైలు వేగం", "रेलगाड़ी की चाल"),
        T("A train covers {distance} km in {hours} hours.", "ఒక రైలు {hours} గంటల్లో {distance} km వెళ్తుంది.", "एक रेलगाड़ी {hours} घंटे में {distance} km चलती है।"),
        T("Find its speed in km/h.", "దాని వేగం (km/h) కనుగొనండి.", "उसकी चाल (km/h) निकालिए।"),
        {"distance": T("Distance (km)", "దూరం (km)", "दूरी (km)"), "hours": T("Hours", "గంటలు", "घंटे")},
        {"distance": "distance in kilometres", "hours": "time in hours"},
        unit="km/h", academic=True, interests=("mathematics",),
    ),
    _scene(
        "ratio-cooking", "ratio", "cooking",
        T("Cooking rice for everyone", "అందరికీ అన్నం", "सबके लिए चावल"),
        T("A recipe uses {first} cups of rice with {second} cups of water. Today you cook {more} cups of rice.", "ఒక వంటకంలో {first} కప్పుల బియ్యానికి {second} కప్పుల నీళ్ళు. ఈ రోజు {more} కప్పుల బియ్యం వండుతున్నారు.", "रेसिपी में {first} कप चावल के साथ {second} कप पानी लगता है। आज आप {more} कप चावल पका रहे हैं।"),
        T("How many cups of water do you need?", "ఎన్ని కప్పుల నీళ్ళు కావాలి?", "कितने कप पानी चाहिए?"),
        {"first": T("Rice (cups)", "బియ్యం (కప్పులు)", "चावल (कप)"), "second": T("Water (cups)", "నీళ్ళు (కప్పులు)", "पानी (कप)"), "more": T("Today's rice", "నేటి బియ్యం", "आज के चावल")},
        {"first": "cups of rice in the recipe", "second": "cups of water in the recipe", "more": "cups of rice cooked today"},
        interests=("cooking",),
    ),
    _scene(
        "ratio-art", "ratio", "household",
        T("Mixing paint", "రంగు కలపడం", "रंग मिलाना"),
        T("To make green, you mix {first} spoons of blue with {second} spoons of yellow. Now you use {more} spoons of blue.", "ఆకుపచ్చ రంగుకు {first} చెంచాల నీలానికి {second} చెంచాల పసుపు కలుపుతారు. ఇప్పుడు {more} చెంచాల నీలం వాడారు.", "हरा रंग बनाने के लिए {first} चम्मच नीले में {second} चम्मच पीला मिलाते हैं। अब आप {more} चम्मच नीला लेते हैं।"),
        T("How many spoons of yellow do you need?", "ఎన్ని చెంచాల పసుపు కావాలి?", "कितने चम्मच पीला चाहिए?"),
        {"first": T("Blue", "నీలం", "नीला"), "second": T("Yellow", "పసుపు", "पीला"), "more": T("Blue now", "ఇప్పటి నీలం", "अब नीला")},
        {"first": "spoons of blue in the mix", "second": "spoons of yellow in the mix", "more": "spoons of blue used now"},
        interests=("art",),
    ),
    _scene(
        "fraction-cooking", "fraction", "cooking",
        T("Pizza party share", "పిజ్జా పార్టీలో వాటా", "पिज़्ज़ा पार्टी का हिस्सा"),
        T("There are {total} pizza slices at a party. Your group gets {numerator}/{denominator} of them.", "పార్టీలో {total} పిజ్జా ముక్కలు ఉన్నాయి. మీ బృందానికి వాటిలో {numerator}/{denominator} వంతు.", "पार्टी में पिज़्ज़ा के {total} टुकड़े हैं। आपके समूह को उनका {numerator}/{denominator} हिस्सा मिलता है।"),
        T("How many slices does your group get?", "మీ బృందానికి ఎన్ని ముక్కలు వస్తాయి?", "आपके समूह को कितने टुकड़े मिलेंगे?"),
        {"numerator": T("Top number", "లవం", "अंश"), "denominator": T("Bottom number", "హారం", "हर"), "total": T("Slices", "ముక్కలు", "टुकड़े")},
        {"numerator": "top number of the fraction", "denominator": "bottom number of the fraction", "total": "total slices"},
        interests=("cooking",),
    ),
    _scene(
        "fraction-school", "fraction", "school",
        T("Who cycles to school?", "సైకిల్‌పై బడికి ఎవరు?", "साइकिल से स्कूल कौन आता है?"),
        T("A class has {total} students, and {numerator}/{denominator} of them cycle to school.", "ఒక తరగతిలో {total} మంది విద్యార్థులు, వారిలో {numerator}/{denominator} మంది సైకిల్‌పై వస్తారు.", "एक कक्षा में {total} छात्र हैं, उनमें से {numerator}/{denominator} साइकिल से आते हैं।"),
        T("How many students cycle?", "ఎంత మంది సైకిల్‌పై వస్తారు?", "कितने छात्र साइकिल से आते हैं?"),
        {"numerator": T("Top number", "లవం", "अंश"), "denominator": T("Bottom number", "హారం", "हर"), "total": T("Students", "విద్యార్థులు", "छात्र")},
        {"numerator": "top number of the fraction", "denominator": "bottom number of the fraction", "total": "total students"},
        interests=("sports", "mathematics"),
    ),
    _scene(
        "average-cricket", "average", "cricket",
        T("Batting average", "బ్యాటింగ్ సగటు", "बल्लेबाज़ी औसत"),
        T("A batter scored {v1}, {v2}, {v3} and {v4} runs in 4 matches.", "ఒక బ్యాటర్ 4 మ్యాచ్‌ల్లో {v1}, {v2}, {v3}, {v4} పరుగులు చేశాడు.", "एक बल्लेबाज़ ने 4 मैचों में {v1}, {v2}, {v3} और {v4} रन बनाए।"),
        T("What is the average score?", "సగటు స్కోరు ఎంత?", "औसत स्कोर क्या है?"),
        {"v1": T("Match 1", "మ్యాచ్ 1", "मैच 1"), "v2": T("Match 2", "మ్యాచ్ 2", "मैच 2"), "v3": T("Match 3", "మ్యాచ్ 3", "मैच 3"), "v4": T("Match 4", "మ్యాచ్ 4", "मैच 4")},
        {"v1": "runs in match 1", "v2": "runs in match 2", "v3": "runs in match 3", "v4": "runs in match 4"},
        interests=("cricket", "sports"),
    ),
    _scene(
        "average-weather", "average", "environment",
        T("The week's temperature", "ఉష్ణోగ్రతల సగటు", "तापमान का औसत"),
        T("The noon temperatures on 4 days were {v1}, {v2}, {v3} and {v4} degrees.", "4 రోజుల మధ్యాహ్న ఉష్ణోగ్రతలు {v1}, {v2}, {v3}, {v4} డిగ్రీలు.", "4 दिनों का दोपहर का तापमान {v1}, {v2}, {v3} और {v4} डिग्री था।"),
        T("What is the average temperature?", "సగటు ఉష్ణోగ్రత ఎంత?", "औसत तापमान क्या है?"),
        {"v1": T("Day 1", "రోజు 1", "दिन 1"), "v2": T("Day 2", "రోజు 2", "दिन 2"), "v3": T("Day 3", "రోజు 3", "दिन 3"), "v4": T("Day 4", "రోజు 4", "दिन 4")},
        {"v1": "temperature on day 1", "v2": "temperature on day 2", "v3": "temperature on day 3", "v4": "temperature on day 4"},
        interests=("nature", "science"),
    ),
    _scene(
        "profit-school", "profit", "school",
        T("School fair stall", "స్కూల్ మేళా స్టాల్", "स्कूल मेले का स्टॉल"),
        T("Your class spent ₹{cost} on a lemonade stall and collected ₹{selling} from sales.", "మీ తరగతి నిమ్మరసం స్టాల్‌కు ₹{cost} ఖర్చు చేసి, అమ్మకాల ద్వారా ₹{selling} సంపాదించింది.", "आपकी कक्षा ने नींबू पानी के स्टॉल पर ₹{cost} खर्च किए और बिक्री से ₹{selling} मिले।"),
        T("How much profit did your class make?", "మీ తరగతికి ఎంత లాభం వచ్చింది?", "आपकी कक्षा को कितना लाभ हुआ?"),
        {"selling": T("Sales", "అమ్మకాలు", "बिक्री"), "cost": T("Spent", "ఖర్చు", "खर्च")},
        {"selling": "money collected from sales in rupees", "cost": "money spent in rupees"},
        unit="₹", interests=("shopping", "cooking"),
    ),
    _scene(
        "profit-shopping", "profit", "shopping",
        T("The toy shopkeeper", "బొమ్మల దుకాణదారు", "खिलौना दुकानदार"),
        T("A shopkeeper buys a toy car for ₹{cost} and sells it for ₹{selling}.", "ఒక దుకాణదారు బొమ్మ కారును ₹{cost} కి కొని ₹{selling} కి అమ్ముతాడు.", "एक दुकानदार खिलौना कार ₹{cost} में खरीदकर ₹{selling} में बेचता है।"),
        T("What is the profit?", "లాభం ఎంత?", "लाभ कितना है?"),
        {"selling": T("Sold for", "అమ్మిన ధర", "विक्रय मूल्य"), "cost": T("Bought for", "కొన్న ధర", "क्रय मूल्य")},
        {"selling": "selling price in rupees", "cost": "cost price in rupees"},
        unit="₹", interests=("shopping",),
    ),
    _scene(
        "area-household", "area", "household",
        T("A new floor mat", "కొత్త నేల చాప", "नई चटाई"),
        T("Your study room floor is {length} m long and {width} m wide.", "మీ చదువుల గది నేల పొడవు {length} m, వెడల్పు {width} m.", "आपके पढ़ने के कमरे का फ़र्श {length} m लंबा और {width} m चौड़ा है।"),
        T("What is the area of the floor in square metres?", "నేల వైశాల్యం ఎన్ని చదరపు మీటర్లు?", "फ़र्श का क्षेत्रफल कितने वर्ग मीटर है?"),
        {"length": T("Length (m)", "పొడవు (m)", "लंबाई (m)"), "width": T("Width (m)", "వెడల్పు (m)", "चौड़ाई (m)")},
        {"length": "length in metres", "width": "width in metres"},
        unit="m²", interests=("art",),
    ),
    _scene(
        "area-garden", "area", "environment",
        T("The school garden", "బడి తోట", "स्कूल का बगीचा"),
        T("A rectangular school garden is {length} m long and {width} m wide.", "దీర్ఘచతురస్ర బడి తోట పొడవు {length} m, వెడల్పు {width} m.", "स्कूल का आयताकार बगीचा {length} m लंबा और {width} m चौड़ा है।"),
        T("How many square metres of grass will it hold?", "అందులో ఎన్ని చదరపు మీటర్ల గడ్డి పడుతుంది?", "उसमें कितने वर्ग मीटर घास लगेगी?"),
        {"length": T("Length (m)", "పొడవు (m)", "लंबाई (m)"), "width": T("Width (m)", "వెడల్పు (m)", "चौड़ाई (m)")},
        {"length": "length in metres", "width": "width in metres"},
        unit="m²", interests=("nature",),
    ),
    _scene(
        "chance-bag", "chance", "school",
        T("Pick a ball", "ఒక బంతి తీయండి", "एक गेंद चुनें"),
        T("A bag has {total} balls, and {wanted} of them are red.", "ఒక సంచిలో {total} బంతులు, వాటిలో {wanted} ఎరుపు.", "एक थैले में {total} गेंदें हैं, उनमें {wanted} लाल हैं।"),
        T("What is the percentage chance of picking a red ball?", "ఎరుపు బంతి వచ్చే అవకాశం ఎంత శాతం?", "लाल गेंद आने की संभावना कितने प्रतिशत है?"),
        {"wanted": T("Red", "ఎరుపు", "लाल"), "total": BALLS},
        {"wanted": "number of red balls", "total": "total balls in the bag"},
        unit="%", interests=("science", "mathematics"),
    ),
    _scene(
        "chance-cricket", "chance", "cricket",
        T("Lucky practice balls", "అదృష్ట బంతులు", "किस्मत वाली गेंदें"),
        T("A coach's bucket has {total} practice balls, and {wanted} of them are new.", "కోచ్ బకెట్‌లో {total} ప్రాక్టీస్ బంతులు, వాటిలో {wanted} కొత్తవి.", "कोच की बाल्टी में {total} अभ्यास गेंदें हैं, उनमें {wanted} नई हैं।"),
        T("What is the percentage chance of drawing a new ball?", "కొత్త బంతి వచ్చే అవకాశం ఎంత శాతం?", "नई गेंद निकलने की संभावना कितने प्रतिशत है?"),
        {"wanted": T("New", "కొత్తవి", "नई"), "total": BALLS},
        {"wanted": "number of new balls", "total": "total balls in the bucket"},
        unit="%", interests=("cricket", "sports"),
    ),
    _scene(
        "litres-household", "litres", "household",
        T("Filling the jug", "కూజా నింపడం", "जग भरना"),
        T("Your family's water jug holds {litres} litres.", "మీ ఇంటి నీళ్ళ కూజాలో {litres} లీటర్లు పడతాయి.", "आपके घर के पानी के जग में {litres} लीटर आता है।"),
        T("How many millilitres is that?", "అది ఎన్ని మిల్లీలీటర్లు?", "यह कितने मिलीलीटर है?"),
        {"litres": T("Litres", "లీటర్లు", "लीटर")},
        {"litres": "litres of water"},
        unit="ml", interests=("science", "nature"),
    ),
    _scene(
        "litres-cooking", "litres", "cooking",
        T("Milk for payasam", "పాయసానికి పాలు", "खीर के लिए दूध"),
        T("To make payasam, you pour {litres} litres of milk into the pot.", "పాయసం కోసం గిన్నెలో {litres} లీటర్ల పాలు పోశారు.", "खीर बनाने के लिए आपने बर्तन में {litres} लीटर दूध डाला।"),
        T("How many millilitres of milk is that?", "అది ఎన్ని మిల్లీలీటర్ల పాలు?", "यह कितने मिलीलीटर दूध है?"),
        {"litres": T("Litres", "లీటర్లు", "लीटर")},
        {"litres": "litres of milk"},
        unit="ml", interests=("cooking",),
    ),
    _scene(
        "speed-environment", "speed", "environment",
        T("Flight tracker", "పక్షి ప్రయాణం", "पक्षी की उड़ान"),
        T("A tagged bird flew {distance} km in {hours} hours.", "ఒక పక్షి {hours} గంటల్లో {distance} కి.మీ. ఎగిరింది.", "एक पक्षी {hours} घंटे में {distance} किमी उड़ा।"),
        T("What was its average speed in km/h?", "గంటకు దాని సగటు వేగం ఎన్ని కి.మీ.?", "औसत गति कितने किमी प्रति घंटा थी?"),
        {"distance": T("Distance (km)", "దూరం (km)", "दूरी (km)"), "hours": T("Hours", "గంటలు", "घंटे")},
        {"distance": "flight distance in kilometres", "hours": "flight time in hours"}, unit="km/h", interests=("nature",),
    ),
    _scene(
        "ratio-school", "ratio", "school",
        T("Map scale", "పటం స్కేలు", "नक्शे का पैमाना"),
        T("On a map, {first} cm represents {second} km. A trail measures {more} cm.", "పటంలో {first} సెం.మీ. అంటే {second} కి.మీ. ఒక దారి పొడవు పటంలో {more} సెం.మీ.", "नक्शे में {first} सेमी का मतलब {second} किमी है। एक रास्ता नक्शे में {more} सेमी है।"),
        T("How long is the real trail in km?", "అసలు దారి ఎన్ని కి.మీ.?", "असल रास्ता कितने किमी है?"),
        {"first": T("Scale (cm)", "స్కేలు (cm)", "पैमाना (cm)"), "second": T("Real (km)", "అసలు (km)", "असल (km)"), "more": T("Trail (cm)", "దారి (cm)", "रास्ता (cm)")},
        {"first": "map scale in cm", "second": "corresponding distance in km", "more": "trail length in cm on map"},
        unit="km", interests=("mathematics",),
    ),
    _scene(
        "fraction-environment", "fraction", "environment",
        T("New leaves", "కొత్త ఆకులు", "नई पत्तियाँ"),
        T("Of {total} seedlings, {numerator}/{denominator} have new leaves.", "{total} మొక్కల్లో {numerator}/{denominator} భాగానికి కొత్త ఆకులు వచ్చాయి.", "{total} पौधों में से {numerator}/{denominator} हिस्से में नई पत्तियाँ आईं।"),
        T("How many have new leaves?", "ఎన్ని మొక్కలకు కొత్త ఆకులు వచ్చాయి?", "कितने पौधों में नई पत्तियाँ आईं?"),
        {"numerator": T("Numerator", "లవం", "अंश"), "denominator": T("Denominator", "హారం", "हर"), "total": T("Plants", "మొక్కలు", "पौधे")},
        {"numerator": "fraction numerator", "denominator": "fraction denominator", "total": "number of seedlings"},
        interests=("nature",),
    ),
    _scene(
        "average-mobile", "average", "mobile",
        T("Screen time", "స్క్రీన్ సమయం", "स्क्रीन पर समय"),
        T("Your daily screen times were {v1}, {v2}, {v3} and {v4} minutes.", "రోజువారీ స్క్రీన్ సమయాలు {v1}, {v2}, {v3}, {v4} నిమిషాలు.", "रोज़ का स्क्रीन समय {v1}, {v2}, {v3} और {v4} मिनट था।"),
        T("What was the daily average in minutes?", "రోజుకు సగటున ఎన్ని నిమిషాలు?", "रोज़ औसतन कितने मिनट?"),
        {f"v{i}": T(f"Day {i}", f"రోజు {i}", f"दिन {i}") for i in range(1, 5)},
        {f"v{i}": f"minutes on day {i}" for i in range(1, 5)}, interests=("technology",),
    ),
    _scene(
        "profit-cooking", "profit", "cooking",
        T("Bakery earnings", "బేకరీ లాభం", "बेकरी का लाभ"),
        T("A bakery spent ₹{cost} and sold the batch for ₹{selling}.", "బేకరీ ₹{cost} ఖర్చు చేసి ఆ సరుకును ₹{selling}కు అమ్మింది.", "बेकरी ने ₹{cost} खर्च किए और सामान ₹{selling} में बेचा।"),
        T("How much profit did it make?", "లాభం ఎంత?", "कितना लाभ हुआ?"),
        {"selling": T("Sales", "అమ్మకాలు", "बिक्री"), "cost": T("Cost", "ఖర్చు", "खर्च")},
        {"selling": "total sales in rupees", "cost": "total cost in rupees"}, unit="₹", interests=("cooking",),
    ),
    _scene(
        "area-school", "area", "school",
        T("School stage", "పాఠశాల వేదిక", "स्कूल का मंच"),
        T("A rectangular stage is {length} m long and {width} m wide.", "దీర్ఘచతురస్ర వేదిక పొడవు {length} మీ., వెడల్పు {width} మీ.", "आयताकार मंच की लंबाई {length} मीटर और चौड़ाई {width} मीटर है।"),
        T("What is its area in square metres?", "వైశాల్యం ఎన్ని చదరపు మీటర్లు?", "क्षेत्रफल कितने वर्ग मीटर है?"),
        {"length": T("Length (m)", "పొడవు (m)", "लंबाई (m)"), "width": T("Width (m)", "వెడల్పు (m)", "चौड़ाई (m)")},
        {"length": "length in metres", "width": "width in metres"}, unit="m²", interests=("art",),
    ),
    _scene(
        "chance-household", "chance", "household",
        T("Lucky draw", "లక్కీ డ్రా", "लकी ड्रॉ"),
        T("A box holds {total} tickets, including {wanted} winners.", "పెట్టెలో మొత్తం {total} టికెట్లు ఉన్నాయి. వాటిలో {wanted} గెలిచేవి.", "डिब्बे में कुल {total} टिकट हैं जिनमें {wanted} जीतने वाले हैं।"),
        T("What is the chance of winning on a random draw, in percent?", "ఒక టికెట్ తీస్తే గెలిచే అవకాశం ఎంత శాతం?", "बिना देखे टिकट निकालने पर जीतने की कितने प्रतिशत संभावना है?"),
        {"wanted": T("Winners", "గెలిచేవి", "विजेता"), "total": T("Tickets", "టికెట్లు", "टिकट")},
        {"wanted": "winning tickets", "total": "all tickets"}, unit="%", interests=("mathematics",),
    ),
    _scene(
        "litres-travel", "litres", "travel",
        T("Trip supplies", "ప్రయాణానికి నీరు", "सफ़र के लिए पानी"),
        T("The team packs {litres} litres of water for a trip.", "ప్రయాణానికి జట్టు {litres} లీటర్ల నీరు తీసుకుంది.", "टीम ने सफ़र के लिए {litres} लीटर पानी रखा।"),
        T("How many millilitres is that?", "అది ఎన్ని మిల్లీలీటర్లు?", "यह कितने मिलीलीटर है?"),
        {"litres": T("Litres", "లీటర్లు", "लीटर")}, {"litres": "litres of water"}, unit="ml", interests=("sports",),
    ),
]

BLUEPRINT_BY_ID = {b.id: b for b in BLUEPRINTS}
SCENE_BY_ID = {s.id: s for s in SCENES}
# Only created with a learner-confirmed receipt. Never sampled as a random scene.
SCENE_BY_ID["receipt-line"] = _scene(
    "receipt-line", "unit-rate", "shopping",
    T("Your receipt", "మీ బిల్లు", "आपका बिल"),
    T("Your receipt shows {count} identical items for ₹{total} in all.", "మీ బిల్లులో {count} ఒకే రకమైన వస్తువుల మొత్తం ధర ₹{total}.", "आपके बिल में {count} एक जैसी चीज़ों का कुल दाम ₹{total} है।"),
    T("What did each item cost?", "ఒక్కో వస్తువు ధర ఎంత?", "एक चीज़ की कीमत कितनी थी?"),
    {"total": PRICE, "count": T("Quantity", "సంఖ్య", "मात्रा")},
    {"total": "total price for this line in rupees", "count": "quantity of identical items"},
    unit="₹", interests=("shopping",),
)

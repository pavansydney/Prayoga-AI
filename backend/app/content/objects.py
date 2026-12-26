"""Built-in demonstration objects for the Scan screen. Values in their challenges are labelled examples."""

from app.content.schema import DemoObject, T

OBJECTS = [
    DemoObject(
        id="ceiling-fan", name=T("Ceiling fan", "సీలింగ్ ఫ్యాన్", "छत का पंखा"),
        keywords=["fan", "ceiling fan", "ఫ్యాన్", "पंखा"],
        concept_ids=["rotation", "electrical-energy", "airflow"], challenge_id="rotation-f",
        notice=T("It repeats the same turn again and again, using electricity to move air.", "ఇది ఒకే చుట్టును పదేపదే తిరుగుతూ కరెంట్‌తో గాలిని కదిలిస్తుంది.", "यह बार-बार घूमता है और बिजली से हवा चलाता है।"),
    ),
    DemoObject(
        id="receipt", name=T("Shopping receipt", "షాపింగ్ రసీదు", "खरीदारी की रसीद"),
        keywords=["receipt", "bill", "shopping", "shampoo", "రసీదు", "షాంపూ", "रसीद", "शैम्पू"],
        concept_ids=["unit-rates", "percentages"], challenge_id="unit-rates-f",
        notice=T("Prices and quantities together tell you which pack is better value.", "ధరలు, పరిమాణాలు కలిపి ఏ ప్యాక్ లాభదాయకమో చెబుతాయి.", "कीमत और मात्रा मिलकर बताती हैं कि कौन-सा पैक सस्ता है।"),
    ),
    DemoObject(
        id="scoreboard", name=T("Cricket scoreboard", "క్రికెట్ స్కోర్‌బోర్డ్", "क्रिकेट स्कोरबोर्ड"),
        keywords=["scoreboard", "cricket", "score", "overs", "క్రికెట్", "స్కోర్", "क्रिकेट", "स्कोर"],
        concept_ids=["unit-rates", "airflow"], challenge_id="unit-rates-scoreboard",
        notice=T("Runs and overs make a rate: how fast a team is scoring.", "పరుగులు, ఓవర్లు కలిసి రేటు: జట్టు ఎంత వేగంగా స్కోర్ చేస్తోంది.", "रन और ओवर मिलकर दर बनाते हैं: टीम कितनी तेज़ रन बना रही है।"),
    ),
    DemoObject(
        id="water-bottle", name=T("Water bottle", "నీళ్ల సీసా", "पानी की बोतल"),
        keywords=["bottle", "water", "సీసా", "నీళ్లు", "बोतल", "पानी"],
        concept_ids=["unit-rates", "heat-transfer"], challenge_id="unit-rates-bottle",
        notice=T("It holds a measured volume that you can share into glasses.", "ఇందులో కొలిచిన ఘనపరిమాణం ఉంది, గ్లాసుల్లో పంచవచ్చు.", "इसमें नापा हुआ पानी है, जिसे गिलासों में बाँट सकते हैं।"),
    ),
    DemoObject(
        id="calculator", name=T("Calculator", "కాలిక్యులేటర్", "कैलकुलेटर"),
        keywords=["calculator", "discount", "కాలిక్యులేటర్", "कैलकुलेटर"],
        concept_ids=["percentages"], challenge_id="percentages-f",
        notice=T("It can check your answer, but you choose what to calculate.", "ఇది జవాబు సరిచూస్తుంది, కానీ ఏం లెక్కించాలో మీరే నిర్ణయించాలి.", "यह उत्तर जाँच सकता है, पर क्या गिनना है यह आप तय करते हैं।"),
    ),
    DemoObject(
        id="bicycle", name=T("Bicycle", "సైకిల్", "साइकिल"),
        keywords=["bicycle", "cycle", "bike", "సైకిల్", "साइकिल"],
        concept_ids=["circle-area", "rotation", "friction"], challenge_id="circle-area-wheel",
        notice=T("Every wheel turn moves you forward by the distance around the wheel.", "ప్రతి చుట్టుకు చక్రం చుట్టుకొలత అంత ముందుకు వెళతారు.", "हर चक्कर में आप पहिए की परिधि जितना आगे बढ़ते हैं।"),
    ),
    DemoObject(
        id="refrigerator", name=T("Refrigerator", "ఫ్రిజ్", "फ़्रिज"),
        keywords=["fridge", "refrigerator", "ఫ్రిజ్", "फ़्रिज", "फ्रिज"],
        concept_ids=["heat-transfer", "electrical-energy"], challenge_id="heat-transfer-f",
        notice=T("It moves heat from inside to outside.", "ఇది లోపలి వేడిని బయటకు తరలిస్తుంది.", "यह अंदर की गर्मी बाहर भेजता है।"),
    ),
    DemoObject(
        id="pizza", name=T("Pizza", "పిజ్జా", "पिज़्ज़ा"),
        keywords=["pizza", "పిజ్జా", "पिज़्ज़ा", "पिज्जा"],
        concept_ids=["circle-area"], challenge_id="circle-area-f",
        notice=T("It is a circle: its size grows faster than its width.", "ఇది వృత్తం: వెడల్పు కంటే వైశాల్యం వేగంగా పెరుగుతుంది.", "यह वृत्त है: चौड़ाई से तेज़ क्षेत्रफल बढ़ता है।"),
    ),
    DemoObject(
        id="milk-packet", name=T("Milk packet", "పాల ప్యాకెట్", "दूध का पैकेट"),
        keywords=["milk", "packet", "పాలు", "పాల", "दूध"],
        concept_ids=["unit-rates"], challenge_id="unit-rates-milk",
        notice=T("Its label links a volume to a price.", "దీని లేబుల్ ఘనపరిమాణాన్ని ధరతో కలుపుతుంది.", "इसका लेबल मात्रा को कीमत से जोड़ता है।"),
    ),
    DemoObject(
        id="electricity-bill", name=T("Electricity bill", "కరెంట్ బిల్లు", "बिजली का बिल"),
        keywords=["electricity", "current bill", "power bill", "కరెంట్", "विद्युत", "बिजली"],
        concept_ids=["electrical-energy"], challenge_id="electrical-energy-u",
        notice=T("Each unit on the bill is 1 kWh of energy.", "బిల్లులో ప్రతి యూనిట్ 1 kWh శక్తి.", "बिल की हर यूनिट 1 kWh ऊर्जा है।"),
    ),
]

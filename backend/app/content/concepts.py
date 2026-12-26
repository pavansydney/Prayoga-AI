from app.content.schema import Concept, T

SUBJECTS = {
    "mathematics": T("Mathematics", "గణితం", "गणित"),
    "physics": T("Physics", "భౌతిక శాస్త్రం", "भौतिक विज्ञान"),
    "science": T("Everyday Science", "నిత్యజీవిత విజ్ఞానం", "रोज़मर्रा का विज्ञान"),
}

CONCEPTS = [
    Concept(
        id="unit-rates",
        subject="mathematics",
        name=T("Unit price & rates", "యూనిట్ ధర, రేట్లు", "इकाई मूल्य और दर"),
        learning_objective=T(
            "Compare quantities by finding the value of one unit.",
            "ఒక యూనిట్ విలువను కనుగొని పరిమాణాలను పోల్చడం.",
            "एक इकाई का मान निकालकर मात्राओं की तुलना करना।",
        ),
        real_world=T("Choosing better-value packs and plans.", "లాభదాయకమైన ప్యాక్‌లు, ప్లాన్‌లు ఎంచుకోవడం.", "किफ़ायती पैक और प्लान चुनना।"),
        related=["percentages", "rotation"],
    ),
    Concept(
        id="percentages",
        subject="mathematics",
        name=T("Percentages", "శాతాలు", "प्रतिशत"),
        learning_objective=T(
            "Find a percentage of a quantity, including one change after another.",
            "ఒక పరిమాణంలో శాతాన్ని, వరుస మార్పులను లెక్కించడం.",
            "किसी मात्रा का प्रतिशत और लगातार होने वाले बदलाव निकालना।",
        ),
        real_world=T("Understanding discounts and remaining amounts.", "తగ్గింపులు, మిగిలిన పరిమాణాలను అర్థం చేసుకోవడం.", "छूट और बची हुई मात्रा समझना।"),
        related=["unit-rates"],
    ),
    Concept(
        id="speed-time",
        subject="physics",
        name=T("Speed, distance & time", "వేగం, దూరం, కాలం", "चाल, दूरी और समय"),
        learning_objective=T(
            "Use distance = speed × time to find any one of the three.",
            "దూరం = వేగం × కాలం సూత్రంతో మూడింటిలో ఏదైనా కనుగొనడం.",
            "दूरी = चाल × समय से तीनों में से कोई भी निकालना।",
        ),
        real_world=T("Estimating travel time and storm distance.", "ప్రయాణ సమయం, మెరుపు దూరం అంచనా వేయడం.", "यात्रा का समय और बिजली की दूरी का अनुमान।"),
        related=["unit-rates", "rotation"],
    ),
    Concept(
        id="pythagoras",
        subject="mathematics",
        name=T("Pythagoras theorem", "పైథాగరస్ సిద్ధాంతం", "पाइथागोरस प्रमेय"),
        learning_objective=T(
            "Find a diagonal from two perpendicular sides.",
            "లంబంగా ఉన్న రెండు భుజాల నుండి కర్ణాన్ని కనుగొనడం.",
            "दो लंबवत भुजाओं से विकर्ण निकालना।",
        ),
        real_world=T("Measuring diagonals and shortcuts.", "కర్ణాలు, అడ్డదారులను కొలవడం.", "विकर्ण और छोटे रास्ते नापना।"),
        related=["circle-area"],
    ),
    Concept(
        id="circle-area",
        subject="mathematics",
        name=T("Circles: area & distance", "వృత్తం: వైశాల్యం, చుట్టుకొలత", "वृत्त: क्षेत्रफल और परिधि"),
        learning_objective=T(
            "Relate a circle's radius to its area and circumference.",
            "వృత్త వ్యాసార్థానికి, వైశాల్యం-చుట్టుకొలతలకు ఉన్న సంబంధం తెలుసుకోవడం.",
            "वृत्त की त्रिज्या का क्षेत्रफल और परिधि से संबंध समझना।",
        ),
        real_world=T("Comparing pizza sizes and wheel travel.", "పిజ్జా సైజులు, చక్రం దూరం పోల్చడం.", "पिज़्ज़ा के आकार और पहिए की दूरी की तुलना।"),
        related=["pythagoras", "rotation"],
    ),
    Concept(
        id="rotation",
        subject="mathematics",
        name=T("Rotation & frequency", "భ్రమణం, పౌనఃపున్యం", "घूर्णन और आवृत्ति"),
        learning_objective=T(
            "Convert a repeating rate between time periods.",
            "పునరావృత రేటును వేర్వేరు కాల వ్యవధులకు మార్చడం.",
            "दोहराव की दर को अलग-अलग समय अवधि में बदलना।",
        ),
        real_world=T("Fans, wheels and heartbeats.", "ఫ్యాన్లు, చక్రాలు, గుండె చప్పుడు.", "पंखे, पहिए और दिल की धड़कन।"),
        related=["unit-rates", "electrical-energy"],
    ),
    Concept(
        id="electrical-energy",
        subject="physics",
        name=T("Electrical energy", "విద్యుత్ శక్తి", "विद्युत ऊर्जा"),
        learning_objective=T(
            "Calculate energy from power and time.",
            "శక్తి వినియోగాన్ని పవర్, సమయం నుండి లెక్కించడం.",
            "शक्ति और समय से ऊर्जा निकालना।",
        ),
        real_world=T("Understanding an electricity bill.", "కరెంట్ బిల్లును అర్థం చేసుకోవడం.", "बिजली का बिल समझना।"),
        related=["rotation"],
    ),
    Concept(
        id="pressure-boiling",
        subject="science",
        name=T("Pressure & boiling", "పీడనం, మరిగే స్థానం", "दाब और क्वथन"),
        learning_objective=T(
            "Explain how air pressure changes the boiling point of water.",
            "గాలి పీడనం నీటి మరిగే స్థానాన్ని ఎలా మారుస్తుందో వివరించడం.",
            "हवा का दाब पानी के क्वथनांक को कैसे बदलता है, समझाना।",
        ),
        real_world=T("Pressure cookers and mountain cooking.", "ప్రెషర్ కుక్కర్లు, కొండల్లో వంట.", "प्रेशर कुकर और पहाड़ों पर खाना पकाना।"),
        related=["heat-transfer", "airflow"],
    ),
    Concept(
        id="heat-transfer",
        subject="science",
        name=T("Heat transfer", "ఉష్ణ బదిలీ", "ऊष्मा स्थानांतरण"),
        learning_objective=T(
            "Track where heat moves in everyday cooling.",
            "చల్లబరచడంలో వేడి ఎక్కడికి వెళుతుందో గుర్తించడం.",
            "ठंडा करने में ऊष्मा कहाँ जाती है, पहचानना।",
        ),
        real_world=T("Refrigerators and clay pots.", "ఫ్రిజ్‌లు, మట్టి కుండలు.", "फ़्रिज और मिट्टी के घड़े।"),
        related=["pressure-boiling"],
    ),
    Concept(
        id="friction",
        subject="physics",
        name=T("Friction", "ఘర్షణ", "घर्षण"),
        learning_objective=T(
            "Explain when friction helps and when we reduce it.",
            "ఘర్షణ ఎప్పుడు సహాయపడుతుందో, ఎప్పుడు తగ్గిస్తామో వివరించడం.",
            "घर्षण कब मदद करता है और कब घटाते हैं, समझाना।",
        ),
        real_world=T("Tyre grooves and carrom boards.", "టైర్ గాడులు, క్యారమ్ బోర్డులు.", "टायर के खांचे और कैरम बोर्ड।"),
        related=["airflow"],
    ),
    Concept(
        id="light-shadows",
        subject="physics",
        name=T("Light & shadows", "కాంతి, నీడలు", "प्रकाश और छाया"),
        learning_objective=T(
            "Predict how shadows change with the position of light.",
            "కాంతి స్థానంతో నీడలు ఎలా మారతాయో ఊహించడం.",
            "प्रकाश की जगह से छाया कैसे बदलती है, अनुमान लगाना।",
        ),
        real_world=T("Sundials and shadow play.", "సూర్యగడియారాలు, నీడల ఆట.", "धूपघड़ी और छाया का खेल।"),
        related=["speed-time"],
    ),
    Concept(
        id="airflow",
        subject="physics",
        name=T("Air pressure & airflow", "గాలి పీడనం, ప్రవాహం", "वायु दाब और प्रवाह"),
        learning_objective=T(
            "Explain how moving air creates pressure differences that push objects.",
            "కదిలే గాలి పీడన తేడాలతో వస్తువులను ఎలా నెడుతుందో వివరించడం.",
            "चलती हवा दाब के अंतर से चीज़ों को कैसे धकेलती है, समझाना।",
        ),
        real_world=T("Cricket swing and curving footballs.", "క్రికెట్ స్వింగ్, వంగే ఫుట్‌బాల్.", "क्रिकेट स्विंग और मुड़ती फ़ुटबॉल।"),
        related=["friction", "pressure-boiling"],
    ),
]

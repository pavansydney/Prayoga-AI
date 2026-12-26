from app.content.schema import (
    Calculation,
    Challenge,
    Misconception,
    Option,
    Reasoning,
    Slider,
    T,
    same,
)


def O(id: str, en: str, te: str, hi: str) -> Option:
    return Option(id=id, text=T(en, te, hi))


def M(match: str | float, code: str, en: str, te: str, hi: str) -> Misconception:
    return Misconception(match=match, code=code, feedback=T(en, te, hi))


def C(formula: str, *args: float) -> Calculation:
    return Calculation(formula=formula, args=args)


UNIT_RATE_CHALLENGES = [
    Challenge(
        id="unit-rates-a", concept_id="unit-rates", context_type="academic", answer_type="numeric",
        difficulty=1, interests=["mathematics"],
        title=T("Price of one", "ఒక్కదాని ధర", "एक की कीमत"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T(
            "6 notebooks cost ₹150. What does 1 notebook cost?",
            "6 నోట్‌బుక్‌ల ధర ₹150. ఒక నోట్‌బుక్ ధర ఎంత?",
            "6 कॉपियों की कीमत ₹150 है। 1 कॉपी की कीमत क्या है?",
        ),
        calculation=C("quotient", 150, 6), unit="₹",
        hints=[
            T("Share the total equally among the notebooks.", "మొత్తం ధరను నోట్‌బుక్‌లకు సమానంగా పంచండి.", "कुल कीमत को कॉपियों में बराबर बाँटें।"),
            T("Divide 150 by 6.", "150 ను 6 తో భాగించండి.", "150 को 6 से भाग दें।"),
        ],
        explanation=T("₹150 ÷ 6 = ₹25 per notebook.", "₹150 ÷ 6 = ఒక్కో నోట్‌బుక్ ₹25.", "₹150 ÷ 6 = ₹25 प्रति कॉपी।"),
        misconceptions=[
            M(900, "multiplied-instead", "You multiplied. One notebook must cost less than six.", "మీరు గుణించారు. ఒక్క నోట్‌బుక్ ఆరింటి కంటే తక్కువే ఉండాలి.", "आपने गुणा कर दिया। एक कॉपी की कीमत छह से कम होगी।"),
        ],
    ),
    Challenge(
        id="unit-rates-f", concept_id="unit-rates", context_type="familiar", answer_type="numeric",
        difficulty=2, interests=["shopping", "mathematics", "cooking"],
        title=T("Which shampoo is better value?", "ఏ షాంపూ లాభదాయకం?", "कौन-सा शैम्पू सस्ता पड़ता है?"),
        context=T(
            "Supermarket: Bottle A is 200 ml for ₹180. Bottle B is 350 ml for ₹280.",
            "సూపర్‌మార్కెట్: సీసా A 200 ml ₹180. సీసా B 350 ml ₹280.",
            "सुपरमार्केट: बोतल A 200 ml ₹180 की है। बोतल B 350 ml ₹280 की है।",
        ),
        question=T(
            "For the better-value bottle, what does 100 ml cost?",
            "లాభదాయకమైన సీసాలో 100 ml ధర ఎంత?",
            "सस्ती पड़ने वाली बोतल में 100 ml की कीमत क्या है?",
        ),
        calculation=C("unit_price", 280, 350, 100), unit="₹",
        hints=[
            T("Compare the price of the same amount, such as 100 ml, in each bottle.", "రెండు సీసాల్లో ఒకే పరిమాణం, అంటే 100 ml ధరను పోల్చండి.", "दोनों बोतलों में बराबर मात्रा, जैसे 100 ml, की कीमत की तुलना करें।"),
            T("A: 180 ÷ 200 × 100. Now do the same for B.", "A: 180 ÷ 200 × 100. ఇప్పుడు B కి కూడా అలాగే చేయండి.", "A: 180 ÷ 200 × 100। अब B के लिए भी ऐसा ही करें।"),
        ],
        explanation=T(
            "A costs ₹90 per 100 ml and B costs ₹80 per 100 ml, so B is better value.",
            "A లో 100 ml ₹90, B లో 100 ml ₹80. కాబట్టి B లాభదాయకం.",
            "A में 100 ml ₹90 का और B में ₹80 का पड़ता है, इसलिए B सस्ती है।",
        ),
        misconceptions=[
            M(90, "picked-costlier-unit", "That is bottle A per 100 ml. Is it really the cheaper one?", "అది సీసా A లో 100 ml ధర. అదే నిజంగా చవకదా?", "यह बोतल A की 100 ml कीमत है। क्या यही सस्ती है?"),
            M(280, "used-total-price", "That is the whole bottle's price. Find the price of just 100 ml.", "అది మొత్తం సీసా ధర. 100 ml ధర మాత్రమే కనుగొనండి.", "यह पूरी बोतल की कीमत है। केवल 100 ml की कीमत निकालें।"),
            M(180, "compared-total-price", "A lower total price does not mean a lower price per ml.", "మొత్తం ధర తక్కువైతే ఒక్కో ml ధర తక్కువని కాదు.", "कम कुल कीमत का मतलब कम प्रति ml कीमत नहीं होता।"),
        ],
        reasoning=Reasoning(
            question=T("Why is that bottle better value?", "ఆ సీసా ఎందుకు లాభదాయకం?", "वह बोतल सस्ती क्यों पड़ती है?"),
            options=[
                O("a", "It costs less for every ml", "ప్రతి ml కి తక్కువ ధర", "हर ml की कीमत कम है"),
                O("b", "Bigger bottles are always cheaper", "పెద్ద సీసాలు ఎప్పుడూ చవక", "बड़ी बोतलें हमेशा सस्ती होती हैं"),
                O("c", "Its total price is lower", "దాని మొత్తం ధర తక్కువ", "उसकी कुल कीमत कम है"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="unit-rates-u", concept_id="unit-rates", context_type="unfamiliar", answer_type="numeric",
        difficulty=3, interests=["technology", "mathematics"],
        title=T("Pick the data plan", "డేటా ప్లాన్ ఎంచుకోండి", "डेटा प्लान चुनें"),
        context=T(
            "Plan A: 40 GB for ₹300. Plan B: 60 GB for ₹420.",
            "ప్లాన్ A: 40 GB ₹300. ప్లాన్ B: 60 GB ₹420.",
            "प्लान A: 40 GB ₹300 में। प्लान B: 60 GB ₹420 में।",
        ),
        question=T(
            "For the better-value plan, what does 1 GB cost?",
            "లాభదాయకమైన ప్లాన్‌లో 1 GB ధర ఎంత?",
            "किफ़ायती प्लान में 1 GB कितने का पड़ता है?",
        ),
        calculation=C("unit_price", 420, 60, 1), unit="₹",
        hints=[
            T("This is like the bottles: compare the same amount of data.", "ఇది సీసాల లాంటిదే: ఒకే పరిమాణం డేటాను పోల్చండి.", "यह बोतलों जैसा ही है: बराबर डेटा की तुलना करें।"),
            T("Find rupees per GB for both plans.", "రెండు ప్లాన్‌ల ఒక్కో GB ధర కనుగొనండి.", "दोनों प्लान में प्रति GB रुपये निकालें।"),
        ],
        explanation=T("A is ₹7.50 per GB and B is ₹7 per GB, so B is better value.", "A లో GB ₹7.50, B లో GB ₹7. కాబట్టి B లాభదాయకం.", "A में ₹7.50 और B में ₹7 प्रति GB, इसलिए B किफ़ायती है।"),
        misconceptions=[
            M(7.5, "picked-costlier-unit", "That is plan A per GB. Compare it with plan B.", "అది ప్లాన్ A లో GB ధర. ప్లాన్ B తో పోల్చండి.", "यह प्लान A की प्रति GB कीमत है। प्लान B से तुलना करें।"),
            M(420, "used-total-price", "That is the whole plan's price, not the price of 1 GB.", "అది మొత్తం ప్లాన్ ధర, 1 GB ధర కాదు.", "यह पूरे प्लान की कीमत है, 1 GB की नहीं।"),
        ],
        reasoning=Reasoning(
            question=T("What makes the comparison fair?", "న్యాయమైన పోలికకు ఏం అవసరం?", "तुलना सही कब होती है?"),
            options=[
                O("a", "Comparing the price of the same amount of data", "ఒకే పరిమాణం డేటా ధరను పోల్చడం", "बराबर डेटा की कीमत की तुलना"),
                O("b", "Choosing whichever has more GB", "ఎక్కువ GB ఉన్నదాన్ని ఎంచుకోవడం", "ज़्यादा GB वाला चुनना"),
                O("c", "Choosing the lower total price", "తక్కువ మొత్తం ధరను ఎంచుకోవడం", "कम कुल कीमत वाला चुनना"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="unit-rates-scoreboard", concept_id="unit-rates", context_type="familiar", answer_type="numeric",
        difficulty=1, interests=["cricket", "sports"],
        title=T("What is the run rate?", "రన్ రేట్ ఎంత?", "रन रेट क्या है?"),
        context=T("Scoreboard: 96 runs in 12 overs.", "స్కోర్‌బోర్డ్: 12 ఓవర్లలో 96 పరుగులు.", "स्कोरबोर्ड: 12 ओवर में 96 रन।"),
        question=T("How many runs per over is that?", "ఒక్కో ఓవర్‌కు ఎన్ని పరుగులు?", "प्रति ओवर कितने रन हुए?"),
        calculation=C("quotient", 96, 12),
        hints=[
            T("Run rate means runs in one over.", "రన్ రేట్ అంటే ఒక ఓవర్‌లో పరుగులు.", "रन रेट यानी एक ओवर के रन।"),
            T("Divide the runs by the overs.", "పరుగులను ఓవర్లతో భాగించండి.", "रनों को ओवरों से भाग दें।"),
        ],
        explanation=T("96 ÷ 12 = 8 runs per over.", "96 ÷ 12 = ఓవర్‌కు 8 పరుగులు.", "96 ÷ 12 = प्रति ओवर 8 रन।"),
        misconceptions=[
            M(1152, "multiplied-instead", "You multiplied runs and overs. A rate shares runs across overs.", "మీరు గుణించారు. రేటు అంటే పరుగులను ఓవర్లకు పంచడం.", "आपने गुणा किया। दर में रन ओवरों में बाँटे जाते हैं।"),
        ],
        reasoning=Reasoning(
            question=T("Why does run rate help compare two innings?", "రెండు ఇన్నింగ్స్‌లను పోల్చడానికి రన్ రేట్ ఎందుకు ఉపయోగం?", "दो पारियों की तुलना में रन रेट क्यों मदद करता है?"),
            options=[
                O("a", "It compares runs for the same number of overs", "ఒకే ఓవర్ల సంఖ్యకు పరుగులను పోలుస్తుంది", "यह बराबर ओवरों के रन की तुलना करता है"),
                O("b", "It counts only the boundaries", "బౌండరీలను మాత్రమే లెక్కిస్తుంది", "यह केवल चौके-छक्के गिनता है"),
                O("c", "More overs always mean a better team", "ఎక్కువ ఓవర్లు అంటే మంచి జట్టు", "ज़्यादा ओवर यानी बेहतर टीम"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="unit-rates-bottle", concept_id="unit-rates", context_type="familiar", answer_type="numeric",
        difficulty=1, interests=["science", "nature", "cooking"],
        title=T("How many glasses?", "ఎన్ని గ్లాసులు?", "कितने गिलास?"),
        context=T("Example values: a 2 L water bottle and 250 ml glasses.", "ఉదాహరణ విలువలు: 2 L నీళ్ల సీసా, 250 ml గ్లాసులు.", "उदाहरण मान: 2 L की पानी की बोतल और 250 ml के गिलास।"),
        question=T("How many full glasses can you pour?", "ఎన్ని నిండు గ్లాసులు పోయగలరు?", "कितने पूरे गिलास भर सकते हैं?"),
        calculation=C("quotient", 2000, 250),
        hints=[
            T("Use the same unit for both first.", "ముందుగా రెండింటికీ ఒకే యూనిట్ వాడండి.", "पहले दोनों को एक ही इकाई में लें।"),
            T("2 L = 2000 ml. How many 250s fit in it?", "2 L = 2000 ml. అందులో ఎన్ని 250 లు పడతాయి?", "2 L = 2000 ml। इसमें कितने 250 आते हैं?"),
        ],
        explanation=T("2000 ml ÷ 250 ml = 8 glasses.", "2000 ml ÷ 250 ml = 8 గ్లాసులు.", "2000 ml ÷ 250 ml = 8 गिलास।"),
        misconceptions=[
            M(125, "mixed-units", "Convert litres to millilitres before dividing.", "భాగించే ముందు లీటర్లను మిల్లీలీటర్లకు మార్చండి.", "भाग देने से पहले लीटर को मिलीलीटर में बदलें।"),
        ],
        reasoning=Reasoning(
            question=T("Why change litres into millilitres?", "లీటర్లను మిల్లీలీటర్లకు ఎందుకు మార్చాలి?", "लीटर को मिलीलीटर में क्यों बदलें?"),
            options=[
                O("a", "Both amounts must be in the same unit", "రెండు పరిమాణాలు ఒకే యూనిట్‌లో ఉండాలి", "दोनों मात्राएँ एक ही इकाई में होनी चाहिए"),
                O("b", "Millilitres make water lighter", "మిల్లీలీటర్లు నీటిని తేలిక చేస్తాయి", "मिलीलीटर से पानी हल्का होता है"),
                O("c", "Litres cannot be divided", "లీటర్లను భాగించలేము", "लीटर को भाग नहीं दिया जा सकता"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="unit-rates-milk", concept_id="unit-rates", context_type="familiar", answer_type="numeric",
        difficulty=1, interests=["cooking", "shopping"],
        title=T("Price of a litre", "లీటరు ధర", "एक लीटर की कीमत"),
        context=T("Example values: a 500 ml milk packet costs ₹33.", "ఉదాహరణ విలువలు: 500 ml పాల ప్యాకెట్ ₹33.", "उदाहरण मान: 500 ml दूध का पैकेट ₹33 का है।"),
        question=T("At the same rate, what does 1 litre cost?", "అదే రేటుతో 1 లీటరు ధర ఎంత?", "इसी दर से 1 लीटर कितने का होगा?"),
        calculation=C("unit_price", 33, 500, 1000), unit="₹",
        hints=[
            T("How many 500 ml packets make 1 litre?", "1 లీటరుకు ఎన్ని 500 ml ప్యాకెట్లు కావాలి?", "1 लीटर में 500 ml के कितने पैकेट?"),
            T("1 litre = 2 packets.", "1 లీటరు = 2 ప్యాకెట్లు.", "1 लीटर = 2 पैकेट।"),
        ],
        explanation=T("Two 500 ml packets make 1 L, so 2 × ₹33 = ₹66.", "రెండు 500 ml ప్యాకెట్లు 1 L, కాబట్టి 2 × ₹33 = ₹66.", "दो पैकेट मिलकर 1 L, इसलिए 2 × ₹33 = ₹66।"),
        misconceptions=[
            M(16.5, "divided-instead", "A litre is more than 500 ml, so it should cost more.", "లీటరు 500 ml కంటే ఎక్కువ, కాబట్టి ధర ఎక్కువ ఉండాలి.", "लीटर 500 ml से ज़्यादा है, इसलिए कीमत ज़्यादा होगी।"),
        ],
        reasoning=Reasoning(
            question=T("What stays the same when you scale up?", "పరిమాణం పెంచినప్పుడు ఏది మారదు?", "मात्रा बढ़ाने पर क्या समान रहता है?"),
            options=[
                O("a", "The price of each millilitre", "ప్రతి మిల్లీలీటరు ధర", "हर मिलीलीटर की कीमत"),
                O("b", "The total price", "మొత్తం ధర", "कुल कीमत"),
                O("c", "The number of packets", "ప్యాకెట్ల సంఖ్య", "पैकेटों की संख्या"),
            ],
            correct="a",
        ),
    ),
]

PERCENTAGE_CHALLENGES = [
    Challenge(
        id="percentages-a", concept_id="percentages", context_type="academic", answer_type="numeric",
        difficulty=1, interests=["mathematics"],
        title=T("Find the percentage", "శాతం కనుగొనండి", "प्रतिशत निकालें"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("What is 20% of 450?", "450 లో 20% ఎంత?", "450 का 20% कितना है?"),
        calculation=C("percent_of", 20, 450),
        hints=[
            T("Per cent means out of every 100.", "శాతం అంటే ప్రతి 100 కి.", "प्रतिशत यानी हर 100 में से।"),
            T("20% = 20/100. Multiply it by 450.", "20% = 20/100. దానిని 450 తో గుణించండి.", "20% = 20/100। इसे 450 से गुणा करें।"),
        ],
        explanation=T("450 × 20/100 = 90.", "450 × 20/100 = 90.", "450 × 20/100 = 90।"),
        misconceptions=[
            M(430, "subtracted-percent", "20% is a share of 450, not 20 subtracted from it.", "20% అంటే 450 లో భాగం, 20 తీసివేయడం కాదు.", "20% यानी 450 का हिस्सा, 20 घटाना नहीं।"),
        ],
    ),
    Challenge(
        id="percentages-f", concept_id="percentages", context_type="familiar", answer_type="numeric",
        difficulty=2, interests=["shopping", "mathematics"],
        title=T("Double discount", "రెండు తగ్గింపులు", "दोहरी छूट"),
        context=T(
            "A jacket costs ₹1000. The shop gives 20% off, then another 10% off the new price.",
            "ఒక జాకెట్ ₹1000. షాపు 20% తగ్గించి, ఆ కొత్త ధరపై మరో 10% తగ్గిస్తుంది.",
            "एक जैकेट ₹1000 की है। दुकान 20% छूट देती है, फिर नई कीमत पर 10% और।",
        ),
        question=T("What is the final price?", "చివరి ధర ఎంత?", "अंतिम कीमत क्या है?"),
        calculation=C("successive_discount", 1000, 20, 10), unit="₹",
        hints=[
            T("The second discount applies to the new, smaller price.", "రెండవ తగ్గింపు కొత్త, తక్కువ ధరపై వర్తిస్తుంది.", "दूसरी छूट नई, घटी हुई कीमत पर लगती है।"),
            T("First find the price after 20% off, then take 10% of that.", "ముందు 20% తగ్గిన ధర కనుగొని, దానిలో 10% తీయండి.", "पहले 20% घटाकर कीमत निकालें, फिर उसका 10% घटाएँ।"),
        ],
        explanation=T("₹1000 → ₹800 after 20% off, then ₹800 − ₹80 = ₹720.", "₹1000 → 20% తగ్గాక ₹800, తర్వాత ₹800 − ₹80 = ₹720.", "₹1000 → 20% छूट के बाद ₹800, फिर ₹800 − ₹80 = ₹720।"),
        misconceptions=[
            M(700, "added-percentages", "You added 20% and 10%. The 10% is taken from the reduced price.", "మీరు 20%, 10% కలిపారు. 10% తగ్గిన ధరపై లెక్కించాలి.", "आपने 20% और 10% जोड़ दिए। 10% घटी कीमत पर लगता है।"),
        ],
        reasoning=Reasoning(
            question=T("Why is it not the same as 30% off?", "ఇది 30% తగ్గింపుతో ఎందుకు సమానం కాదు?", "यह 30% छूट के बराबर क्यों नहीं है?"),
            options=[
                O("a", "The 10% is calculated on a smaller price", "10% తక్కువ ధరపై లెక్కిస్తారు", "10% छोटी कीमत पर गिना जाता है"),
                O("b", "Shops round prices up", "షాపులు ధరను పెంచి చెబుతాయి", "दुकानें कीमत बढ़ाकर गोल करती हैं"),
                O("c", "Discounts cannot be combined", "తగ్గింపులను కలపలేము", "छूट को जोड़ा नहीं जा सकता"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="percentages-u", concept_id="percentages", context_type="unfamiliar", answer_type="numeric",
        difficulty=3, interests=["nature", "science"],
        title=T("The rooftop tank", "పైకప్పు నీటి ట్యాంక్", "छत की पानी की टंकी"),
        context=T(
            "A full tank holds 500 L. 40% is used in the morning, then 50% of what is left.",
            "నిండు ట్యాంక్‌లో 500 L. ఉదయం 40% వాడారు, తర్వాత మిగిలిన దానిలో 50% వాడారు.",
            "भरी टंकी में 500 L पानी है। सुबह 40% खर्च हुआ, फिर बचे हुए का 50%।",
        ),
        question=T("How many litres remain?", "ఎన్ని లీటర్లు మిగిలాయి?", "कितने लीटर बचे?"),
        calculation=C("successive_use", 500, 40, 50), unit="L",
        hints=[
            T("The second percentage is of what is left, not of the full tank.", "రెండవ శాతం మిగిలిన నీటిపై, నిండు ట్యాంక్‌పై కాదు.", "दूसरा प्रतिशत बचे हुए पानी का है, पूरी टंकी का नहीं।"),
            T("After the morning, 60% of 500 L remains.", "ఉదయం తర్వాత 500 L లో 60% మిగులుతుంది.", "सुबह के बाद 500 L का 60% बचता है।"),
        ],
        explanation=T("500 L → 300 L after the morning, then half of 300 L = 150 L remains.", "ఉదయం తర్వాత 300 L, అందులో సగం = 150 L మిగులుతుంది.", "सुबह के बाद 300 L, फिर 300 का आधा = 150 L बचता है।"),
        misconceptions=[
            M(50, "added-percentages", "You treated it as 90% of the full tank. The 50% is of the remaining water.", "మీరు మొత్తంలో 90% గా తీసుకున్నారు. 50% మిగిలిన నీటిపై.", "आपने इसे पूरी टंकी का 90% माना। 50% बचे पानी का है।"),
        ],
        reasoning=Reasoning(
            question=T("What is the second 50% a part of?", "రెండవ 50% దేనిలో భాగం?", "दूसरा 50% किसका हिस्सा है?"),
            options=[
                O("a", "The water left after the morning", "ఉదయం తర్వాత మిగిలిన నీరు", "सुबह के बाद बचा पानी"),
                O("b", "The full tank", "నిండు ట్యాంక్", "पूरी टंकी"),
                O("c", "The water used in the morning", "ఉదయం వాడిన నీరు", "सुबह खर्च हुआ पानी"),
            ],
            correct="a",
        ),
    ),
]

MEASUREMENT_CHALLENGES = [
    Challenge(
        id="speed-time-a", concept_id="speed-time", context_type="academic", answer_type="numeric",
        difficulty=1, interests=["mathematics", "science"],
        title=T("Find the speed", "వేగం కనుగొనండి", "चाल निकालें"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A train covers 150 km in 3 hours. What is its speed in km/h?", "ఒక రైలు 3 గంటల్లో 150 km వెళుతుంది. దాని వేగం (km/h) ఎంత?", "एक रेलगाड़ी 3 घंटे में 150 km चलती है। उसकी चाल (km/h) क्या है?"),
        calculation=C("quotient", 150, 3), unit="km/h",
        hints=[
            T("Speed is distance covered in one hour.", "వేగం అంటే ఒక గంటలో వెళ్ళే దూరం.", "चाल यानी एक घंटे में तय दूरी।"),
            T("Divide distance by time.", "దూరాన్ని కాలంతో భాగించండి.", "दूरी को समय से भाग दें।"),
        ],
        explanation=T("150 km ÷ 3 h = 50 km/h.", "150 km ÷ 3 h = 50 km/h.", "150 km ÷ 3 h = 50 km/h।"),
    ),
    Challenge(
        id="speed-time-f", concept_id="speed-time", context_type="familiar", answer_type="numeric",
        difficulty=2, interests=["technology", "automobiles"],
        title=T("How does a map guess travel time?", "మ్యాప్ ప్రయాణ సమయాన్ని ఎలా ఊహిస్తుంది?", "नक्शा यात्रा का समय कैसे बताता है?"),
        context=T("A map app shows 6 km to school. Traffic moves at about 18 km/h.", "మ్యాప్ యాప్‌లో స్కూలుకు 6 km. ట్రాఫిక్ సుమారు 18 km/h వేగంతో కదులుతోంది.", "मैप ऐप स्कूल तक 6 km दिखाता है। ट्रैफ़िक लगभग 18 km/h से चल रहा है।"),
        question=T("About how many minutes will the trip take?", "ప్రయాణానికి సుమారు ఎన్ని నిమిషాలు?", "यात्रा में लगभग कितने मिनट लगेंगे?"),
        calculation=C("minutes_for", 6, 18), unit="min", unit_choices=["min", "s"],
        hints=[
            T("Time = distance ÷ speed. This gives hours.", "కాలం = దూరం ÷ వేగం. ఇది గంటల్లో వస్తుంది.", "समय = दूरी ÷ चाल। यह घंटों में आता है।"),
            T("6 ÷ 18 is one third of an hour. How many minutes is that?", "6 ÷ 18 అంటే గంటలో మూడవ వంతు. అది ఎన్ని నిమిషాలు?", "6 ÷ 18 यानी घंटे का एक तिहाई। यह कितने मिनट है?"),
        ],
        explanation=T("6 ÷ 18 = 1/3 hour = 20 minutes.", "6 ÷ 18 = 1/3 గంట = 20 నిమిషాలు.", "6 ÷ 18 = 1/3 घंटा = 20 मिनट।"),
        misconceptions=[
            M(0.3333, "forgot-unit-conversion", "That is the time in hours. Convert it to minutes.", "అది గంటల్లో సమయం. నిమిషాల్లోకి మార్చండి.", "यह घंटों में समय है। इसे मिनट में बदलें।"),
            M(108, "multiplied-instead", "You multiplied. Faster speed should mean less time.", "మీరు గుణించారు. వేగం ఎక్కువైతే సమయం తగ్గాలి.", "आपने गुणा किया। तेज़ चाल में समय कम लगता है।"),
        ],
        reasoning=Reasoning(
            question=T("If traffic slows down, what happens to the time?", "ట్రాఫిక్ నెమ్మదిస్తే సమయం ఏమవుతుంది?", "ट्रैफ़िक धीमा हो तो समय का क्या होगा?"),
            options=[
                O("a", "It increases", "పెరుగుతుంది", "बढ़ेगा"),
                O("b", "It decreases", "తగ్గుతుంది", "घटेगा"),
                O("c", "It stays the same", "మారదు", "वही रहेगा"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="speed-time-u", concept_id="speed-time", context_type="unfamiliar", answer_type="numeric",
        difficulty=3, interests=["nature", "space", "science"],
        title=T("Lightning before thunder", "ముందు మెరుపు, తర్వాత ఉరుము", "पहले बिजली, फिर गरज"),
        context=T("You see lightning, and hear the thunder 3 seconds later. Sound travels about 340 m/s.", "మెరుపు కనిపించిన 3 సెకన్లకు ఉరుము వినిపించింది. ధ్వని వేగం సుమారు 340 m/s.", "बिजली चमकने के 3 सेकंड बाद गरज सुनाई दी। ध्वनि लगभग 340 m/s से चलती है।"),
        question=T("How far away was the lightning?", "మెరుపు ఎంత దూరంలో ఉంది?", "बिजली कितनी दूर थी?"),
        calculation=C("product", 340, 3), unit="m", unit_choices=["m", "km"],
        hints=[
            T("Light reaches you almost instantly. The delay is sound's travel time.", "కాంతి దాదాపు వెంటనే చేరుతుంది. ఆలస్యం ధ్వని ప్రయాణ సమయం.", "रोशनी लगभग तुरंत पहुँचती है। देरी ध्वनि का यात्रा समय है।"),
            T("Distance = speed × time.", "దూరం = వేగం × కాలం.", "दूरी = चाल × समय।"),
        ],
        explanation=T("340 m/s × 3 s = 1020 m, about 1 km away.", "340 m/s × 3 s = 1020 m, సుమారు 1 km దూరం.", "340 m/s × 3 s = 1020 m, यानी लगभग 1 km दूर।"),
        misconceptions=[
            M(113.3333, "divided-instead", "Sound covers 340 m each second, so multiply by the seconds.", "ధ్వని ప్రతి సెకనుకు 340 m వెళుతుంది, కాబట్టి సెకన్లతో గుణించండి.", "ध्वनि हर सेकंड 340 m चलती है, इसलिए सेकंड से गुणा करें।"),
        ],
        reasoning=Reasoning(
            question=T("Why do you see the flash first?", "మెరుపు ముందుగా ఎందుకు కనిపిస్తుంది?", "चमक पहले क्यों दिखती है?"),
            options=[
                O("a", "Light travels much faster than sound", "కాంతి ధ్వని కంటే చాలా వేగంగా ప్రయాణిస్తుంది", "प्रकाश ध्वनि से बहुत तेज़ चलता है"),
                O("b", "Thunder is created later", "ఉరుము తర్వాత పుడుతుంది", "गरज बाद में बनती है"),
                O("c", "Eyes are closer than ears", "కళ్ళు చెవుల కంటే దగ్గర", "आँखें कानों से पास हैं"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="pythagoras-a", concept_id="pythagoras", context_type="academic", answer_type="numeric",
        difficulty=1, min_grade=7, interests=["mathematics"],
        title=T("Find the hypotenuse", "కర్ణం కనుగొనండి", "कर्ण निकालें"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A right triangle has shorter sides 6 cm and 8 cm. How long is the hypotenuse?", "లంబకోణ త్రిభుజంలో చిన్న భుజాలు 6 cm, 8 cm. కర్ణం పొడవు ఎంత?", "समकोण त्रिभुज की छोटी भुजाएँ 6 cm और 8 cm हैं। कर्ण कितना लंबा है?"),
        calculation=C("hypotenuse", 6, 8), unit="cm",
        hints=[
            T("Square both shorter sides and add them.", "రెండు చిన్న భుజాలను వర్గం చేసి కలపండి.", "दोनों छोटी भुजाओं का वर्ग करके जोड़ें।"),
            T("36 + 64 = 100. What squared gives 100?", "36 + 64 = 100. ఏ సంఖ్య వర్గం 100?", "36 + 64 = 100। किसका वर्ग 100 है?"),
        ],
        explanation=T("√(6² + 8²) = √100 = 10 cm.", "√(6² + 8²) = √100 = 10 cm.", "√(6² + 8²) = √100 = 10 cm।"),
        misconceptions=[
            M(14, "added-sides", "You added the sides. Add their squares, then take the square root.", "మీరు భుజాలను కలిపారు. వాటి వర్గాలను కలిపి వర్గమూలం తీయండి.", "आपने भुजाएँ जोड़ दीं। उनके वर्ग जोड़कर वर्गमूल लें।"),
            M(100, "forgot-square-root", "100 is the square of the answer. Take the square root.", "100 జవాబు యొక్క వర్గం. వర్గమూలం తీయండి.", "100 उत्तर का वर्ग है। वर्गमूल लें।"),
        ],
    ),
    Challenge(
        id="pythagoras-f", concept_id="pythagoras", context_type="familiar", answer_type="numeric",
        difficulty=2, min_grade=7, interests=["art", "mathematics"],
        title=T("String across the room", "గది అంతటా తోరణం", "कमरे के आर-पार झालर"),
        context=T("Example values: your room's floor is 3 m by 4 m. You want paper bunting from one corner to the opposite corner along the floor plan.", "ఉదాహరణ విలువలు: గది నేల 3 m × 4 m. నేల పటంలో ఒక మూల నుండి ఎదురు మూలకు కాగితపు తోరణం గీయాలి.", "उदाहरण मान: कमरे का फ़र्श 3 m × 4 m है। नक्शे पर एक कोने से सामने वाले कोने तक झालर बनानी है।"),
        question=T("How long must the line be?", "ఆ గీత పొడవు ఎంత?", "वह रेखा कितनी लंबी होगी?"),
        calculation=C("hypotenuse", 3, 4), unit="m", unit_choices=["m", "cm"],
        hints=[
            T("The two walls meet at a right angle.", "రెండు గోడలు లంబకోణంలో కలుస్తాయి.", "दो दीवारें समकोण पर मिलती हैं।"),
            T("The diagonal is the hypotenuse of a triangle with sides 3 and 4.", "కర్ణరేఖ 3, 4 భుజాల త్రిభుజపు కర్ణం.", "विकर्ण 3 और 4 भुजाओं वाले त्रिभुज का कर्ण है।"),
        ],
        explanation=T("√(3² + 4²) = √25 = 5 m.", "√(3² + 4²) = √25 = 5 m.", "√(3² + 4²) = √25 = 5 m।"),
        misconceptions=[
            M(7, "added-sides", "7 m is the path along two walls. The diagonal is shorter.", "7 m రెండు గోడల వెంట దారి. కర్ణరేఖ చిన్నది.", "7 m दो दीवारों के साथ का रास्ता है। विकर्ण छोटा होता है।"),
        ],
        reasoning=Reasoning(
            question=T("Why can you use Pythagoras here?", "ఇక్కడ పైథాగరస్ ఎందుకు వాడవచ్చు?", "यहाँ पाइथागोरस क्यों लागू होता है?"),
            options=[
                O("a", "The walls meet at a right angle", "గోడలు లంబకోణంలో కలుస్తాయి", "दीवारें समकोण पर मिलती हैं"),
                O("b", "Every shape has a hypotenuse", "ప్రతి ఆకారానికి కర్ణం ఉంటుంది", "हर आकृति का कर्ण होता है"),
                O("c", "The room is a square", "గది చతురస్రం", "कमरा वर्गाकार है"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="pythagoras-u", concept_id="pythagoras", context_type="unfamiliar", answer_type="numeric",
        difficulty=3, min_grade=7, interests=["sports", "nature"],
        title=T("The playground shortcut", "ఆటస్థలంలో అడ్డదారి", "मैदान का छोटा रास्ता"),
        context=T("A rectangular playground is 30 m by 40 m. You can walk along two edges or straight across.", "దీర్ఘచతురస్ర ఆటస్థలం 30 m × 40 m. రెండు అంచుల వెంట లేదా నేరుగా అడ్డంగా నడవవచ్చు.", "आयताकार मैदान 30 m × 40 m है। आप दो किनारों से या सीधे तिरछे जा सकते हैं।"),
        question=T("How many metres does the straight path save?", "నేరుగా నడిస్తే ఎన్ని మీటర్లు ఆదా?", "सीधे जाने से कितने मीटर बचते हैं?"),
        calculation=C("shortcut", 30, 40), unit="m",
        hints=[
            T("Find both path lengths first.", "ముందు రెండు దారుల పొడవు కనుగొనండి.", "पहले दोनों रास्तों की लंबाई निकालें।"),
            T("Edges: 30 + 40. Straight across: use Pythagoras.", "అంచులు: 30 + 40. అడ్డంగా: పైథాగరస్ వాడండి.", "किनारे: 30 + 40। तिरछा: पाइथागोरस लगाएँ।"),
        ],
        explanation=T("Edges 70 m, straight path 50 m, so you save 20 m.", "అంచుల దారి 70 m, నేరు దారి 50 m, ఆదా 20 m.", "किनारे से 70 m, सीधा 50 m, यानी 20 m की बचत।"),
        misconceptions=[
            M(50, "answered-diagonal", "50 m is the straight path. The question asks how much you save.", "50 m నేరు దారి. ఎంత ఆదా అవుతుందో అడిగారు.", "50 m सीधा रास्ता है। पूछा है कि कितनी बचत हुई।"),
        ],
        reasoning=Reasoning(
            question=T("Why is the straight path shorter than two edges?", "రెండు అంచుల కంటే నేరు దారి ఎందుకు చిన్నది?", "सीधा रास्ता दो किनारों से छोटा क्यों है?"),
            options=[
                O("a", "A straight line is the shortest way between two points", "రెండు బిందువుల మధ్య సరళరేఖే అతి చిన్న దారి", "दो बिंदुओं के बीच सीधी रेखा सबसे छोटी होती है"),
                O("b", "Grass makes distances smaller", "గడ్డి దూరాన్ని తగ్గిస్తుంది", "घास दूरी घटा देती है"),
                O("c", "Edges are always crowded", "అంచుల్లో ఎప్పుడూ రద్దీ", "किनारों पर हमेशा भीड़ होती है"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="circle-area-a", concept_id="circle-area", context_type="academic", answer_type="numeric",
        difficulty=1, min_grade=7, interests=["mathematics"],
        title=T("Area of a circle", "వృత్త వైశాల్యం", "वृत्त का क्षेत्रफल"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A circle has radius 7 cm. Using π = 22/7, what is its area in cm²?", "వృత్త వ్యాసార్థం 7 cm. π = 22/7 తో వైశాల్యం (cm²) ఎంత?", "वृत्त की त्रिज्या 7 cm है। π = 22/7 लेकर क्षेत्रफल (cm²) क्या है?"),
        calculation=C("circle_area_22_7", 7), unit="cm²",
        hints=[
            T("Area = π × radius × radius.", "వైశాల్యం = π × r × r.", "क्षेत्रफल = π × r × r।"),
            T("22/7 × 7 × 7.", "22/7 × 7 × 7.", "22/7 × 7 × 7।"),
        ],
        explanation=T("22/7 × 7 × 7 = 154 cm².", "22/7 × 7 × 7 = 154 cm².", "22/7 × 7 × 7 = 154 cm²।"),
        misconceptions=[
            M(44, "used-circumference", "44 cm is the distance around the circle, not the area.", "44 cm వృత్త చుట్టుకొలత, వైశాల్యం కాదు.", "44 cm परिधि है, क्षेत्रफल नहीं।"),
        ],
    ),
    Challenge(
        id="circle-area-f", concept_id="circle-area", context_type="familiar", answer_type="mcq",
        difficulty=2, min_grade=7, interests=["cooking", "shopping"],
        title=T("Which pizza deal gives more?", "ఏ పిజ్జా ఆఫర్‌లో ఎక్కువ?", "किस पिज़्ज़ा ऑफ़र में ज़्यादा है?"),
        context=T("Same thickness and price: one 12-inch pizza, or two 8-inch pizzas.", "మందం, ధర ఒకటే: ఒక 12 అంగుళాల పిజ్జా లేదా రెండు 8 అంగుళాల పిజ్జాలు.", "मोटाई और कीमत समान: एक 12 इंच पिज़्ज़ा या दो 8 इंच पिज़्ज़ा।"),
        question=T("Which gives more pizza?", "దేనిలో ఎక్కువ పిజ్జా?", "किसमें ज़्यादा पिज़्ज़ा है?"),
        options=[
            O("one12", "One 12-inch", "ఒక 12 అంగుళాలది", "एक 12 इंच"),
            O("two8", "Two 8-inch", "రెండు 8 అంగుళాలవి", "दो 8 इंच"),
            O("same", "Both the same", "రెండూ సమానం", "दोनों बराबर"),
        ],
        correct_option="one12",
        hints=[
            T("Compare areas, not widths. 12 inch is the diameter.", "వెడల్పు కాదు, వైశాల్యం పోల్చండి. 12 అంగుళాలు వ్యాసం.", "चौड़ाई नहीं, क्षेत्रफल की तुलना करें। 12 इंच व्यास है।"),
            T("Radius 6 gives 36π. Radius 4 gives 16π each.", "వ్యాసార్థం 6 → 36π. వ్యాసార్థం 4 → ఒక్కోటి 16π.", "त्रिज्या 6 → 36π। त्रिज्या 4 → हर एक 16π।"),
        ],
        explanation=T("One 12-inch is 36π; two 8-inch are only 32π. The single big pizza wins.", "12 అంగుళాలది 36π; రెండు 8 అంగుళాలవి 32π మాత్రమే.", "एक 12 इंच 36π है; दो 8 इंच केवल 32π।"),
        misconceptions=[
            M("two8", "compared-diameters", "8 + 8 is more than 12, but area grows with the square of the radius.", "8 + 8 > 12, కానీ వైశాల్యం వ్యాసార్థ వర్గంతో పెరుగుతుంది.", "8 + 8 > 12, पर क्षेत्रफल त्रिज्या के वर्ग से बढ़ता है।"),
        ],
        reasoning=Reasoning(
            question=T("Why can one bigger pizza beat two smaller ones?", "ఒక పెద్ద పిజ్జా రెండు చిన్నవాటిని ఎలా మించుతుంది?", "एक बड़ा पिज़्ज़ा दो छोटों से ज़्यादा कैसे?"),
            options=[
                O("a", "Area depends on radius × radius", "వైశాల్యం r × r పై ఆధారపడుతుంది", "क्षेत्रफल r × r पर निर्भर है"),
                O("b", "Bigger pizzas are thicker", "పెద్ద పిజ్జాలు మందంగా ఉంటాయి", "बड़े पिज़्ज़ा मोटे होते हैं"),
                O("c", "12 is a special number", "12 ప్రత్యేక సంఖ్య", "12 खास संख्या है"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="circle-area-u", concept_id="circle-area", context_type="unfamiliar", answer_type="numeric",
        difficulty=3, min_grade=7, interests=["nature", "science"],
        title=T("The garden sprinkler", "తోట స్ప్రింక్లర్", "बगीचे का स्प्रिंकलर"),
        context=T("One sprinkler waters a circle of radius 10 m. Another reaches 5 m.", "ఒక స్ప్రింక్లర్ 10 m వ్యాసార్థం వరకు, మరొకటి 5 m వరకు తడుపుతుంది.", "एक स्प्रिंकलर 10 m त्रिज्या तक पानी देता है, दूसरा 5 m तक।"),
        question=T("How many times more area does the first one water?", "మొదటిది ఎన్ని రెట్లు ఎక్కువ వైశాల్యం తడుపుతుంది?", "पहला कितने गुना ज़्यादा क्षेत्र सींचता है?"),
        calculation=C("area_ratio", 10, 5),
        hints=[
            T("Work out both areas, leaving π as it is.", "π ను అలాగే ఉంచి రెండు వైశాల్యాలు కనుగొనండి.", "π को वैसे ही रखकर दोनों क्षेत्रफल निकालें।"),
            T("Compare 100π with 25π.", "100π ను 25π తో పోల్చండి.", "100π की 25π से तुलना करें।"),
        ],
        explanation=T("100π ÷ 25π = 4 times the area.", "100π ÷ 25π = 4 రెట్లు.", "100π ÷ 25π = 4 गुना।"),
        misconceptions=[
            M(2, "compared-radii", "Doubling the radius more than doubles the area.", "వ్యాసార్థం రెట్టింపైతే వైశాల్యం రెట్టింపు కంటే ఎక్కువ.", "त्रिज्या दोगुनी होने पर क्षेत्रफल दोगुने से ज़्यादा होता है।"),
        ],
        reasoning=Reasoning(
            question=T("If the radius triples, the area becomes…", "వ్యాసార్థం మూడు రెట్లైతే వైశాల్యం…", "त्रिज्या तीन गुनी हो तो क्षेत्रफल…"),
            options=[
                O("a", "9 times", "9 రెట్లు", "9 गुना"),
                O("b", "3 times", "3 రెట్లు", "3 गुना"),
                O("c", "6 times", "6 రెట్లు", "6 गुना"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="circle-area-wheel", concept_id="circle-area", context_type="familiar", answer_type="numeric",
        difficulty=2, min_grade=6, interests=["sports", "automobiles"],
        title=T("How far does the wheel go?", "చక్రం ఎంత దూరం వెళుతుంది?", "पहिया कितनी दूर जाएगा?"),
        context=T("Example values: a bicycle wheel is 2 m around and makes 50 full turns.", "ఉదాహరణ విలువలు: సైకిల్ చక్రం చుట్టుకొలత 2 m, 50 పూర్తి చుట్లు తిరిగింది.", "उदाहरण मान: साइकिल के पहिए की परिधि 2 m है और वह 50 पूरे चक्कर लगाता है।"),
        question=T("How far has the bicycle moved?", "సైకిల్ ఎంత దూరం కదిలింది?", "साइकिल कितनी दूर गई?"),
        calculation=C("product", 2, 50), unit="m", unit_choices=["m", "km"],
        hints=[
            T("One turn moves the bike by the distance around the wheel.", "ఒక చుట్టుకు సైకిల్ చక్రం చుట్టుకొలత అంత ముందుకు వెళుతుంది.", "एक चक्कर में साइकिल पहिए की परिधि जितनी आगे जाती है।"),
            T("Multiply the distance per turn by the number of turns.", "ఒక చుట్టు దూరాన్ని చుట్ల సంఖ్యతో గుణించండి.", "एक चक्कर की दूरी को चक्करों से गुणा करें।"),
        ],
        explanation=T("2 m × 50 turns = 100 m.", "2 m × 50 చుట్లు = 100 m.", "2 m × 50 चक्कर = 100 m।"),
        misconceptions=[
            M(25, "divided-instead", "Each turn adds 2 m, so multiply.", "ప్రతి చుట్టు 2 m కలుపుతుంది, కాబట్టి గుణించండి.", "हर चक्कर 2 m जोड़ता है, इसलिए गुणा करें।"),
        ],
        reasoning=Reasoning(
            question=T("A bigger wheel making 50 turns would travel…", "పెద్ద చక్రం 50 చుట్లు తిరిగితే…", "बड़ा पहिया 50 चक्कर लगाए तो…"),
            options=[
                O("a", "Farther", "ఎక్కువ దూరం", "ज़्यादा दूर"),
                O("b", "Less far", "తక్కువ దూరం", "कम दूर"),
                O("c", "The same distance", "అదే దూరం", "उतनी ही दूर"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="rotation-a", concept_id="rotation", context_type="academic", answer_type="numeric",
        difficulty=1, interests=["mathematics", "science"],
        title=T("Turns per second", "సెకనుకు చుట్లు", "प्रति सेकंड चक्कर"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A wheel makes 120 turns in 1 minute. How many turns per second?", "ఒక చక్రం 1 నిమిషంలో 120 సార్లు తిరుగుతుంది. సెకనుకు ఎన్ని సార్లు?", "एक पहिया 1 मिनट में 120 चक्कर लगाता है। प्रति सेकंड कितने?"),
        calculation=C("quotient", 120, 60),
        hints=[
            T("1 minute has 60 seconds.", "1 నిమిషంలో 60 సెకన్లు.", "1 मिनट में 60 सेकंड।"),
            T("Divide 120 by 60.", "120 ను 60 తో భాగించండి.", "120 को 60 से भाग दें।"),
        ],
        explanation=T("120 ÷ 60 = 2 turns per second.", "120 ÷ 60 = సెకనుకు 2 చుట్లు.", "120 ÷ 60 = प्रति सेकंड 2 चक्कर।"),
    ),
    Challenge(
        id="rotation-f", concept_id="rotation", context_type="familiar", answer_type="numeric",
        difficulty=2, interests=["science", "technology"],
        title=T("The spinning fan", "తిరిగే ఫ్యాన్", "घूमता पंखा"),
        context=T("Example value: a ceiling fan turns 300 times per minute.", "ఉదాహరణ విలువ: సీలింగ్ ఫ్యాన్ నిమిషానికి 300 సార్లు తిరుగుతుంది.", "उदाहरण मान: एक छत का पंखा प्रति मिनट 300 बार घूमता है।"),
        question=T("How many rotations will it complete in 20 seconds?", "20 సెకన్లలో ఎన్ని చుట్లు తిరుగుతుంది?", "20 सेकंड में यह कितने चक्कर लगाएगा?"),
        calculation=C("events_in", 300, 60, 20),
        hints=[
            T("What part of a minute is 20 seconds?", "20 సెకన్లు నిమిషంలో ఎంత భాగం?", "20 सेकंड मिनट का कितना हिस्सा है?"),
            T("Find turns in one second first.", "ముందు ఒక సెకనులో చుట్లు కనుగొనండి.", "पहले एक सेकंड के चक्कर निकालें।"),
        ],
        explanation=T("300 per minute = 5 per second, so 5 × 20 = 100 rotations.", "నిమిషానికి 300 = సెకనుకు 5, కాబట్టి 5 × 20 = 100.", "300 प्रति मिनट = 5 प्रति सेकंड, इसलिए 5 × 20 = 100।"),
        misconceptions=[
            M(6000, "forgot-unit-conversion", "300 is per minute, but 20 is in seconds.", "300 నిమిషానికి, కానీ 20 సెకన్లు.", "300 प्रति मिनट है, पर 20 सेकंड में है।"),
            M(15, "divided-instead", "Check which number is time. 20 seconds is a third of a minute.", "ఏది కాలమో చూడండి. 20 సెకన్లు నిమిషంలో మూడవ వంతు.", "देखें कौन-सी संख्या समय है। 20 सेकंड मिनट का तिहाई है।"),
        ],
        reasoning=Reasoning(
            question=T("Which idea did you use?", "మీరు ఏ ఆలోచన వాడారు?", "आपने कौन-सा विचार इस्तेमाल किया?"),
            options=[
                O("a", "The fan turns equally in equal times", "సమాన సమయాల్లో సమాన చుట్లు", "बराबर समय में बराबर चक्कर"),
                O("b", "The fan speeds up every second", "ప్రతి సెకను వేగం పెరుగుతుంది", "हर सेकंड पंखा तेज़ होता है"),
                O("c", "Bigger fans turn more", "పెద్ద ఫ్యాన్ ఎక్కువ తిరుగుతుంది", "बड़े पंखे ज़्यादा घूमते हैं"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="rotation-u", concept_id="rotation", context_type="unfamiliar", answer_type="numeric",
        difficulty=3, interests=["sports", "science"],
        title=T("Counting a heartbeat", "గుండె చప్పుడు లెక్కింపు", "धड़कन गिनना"),
        context=T("A resting person's heart beats 19 times in 15 seconds.", "విశ్రాంతిలో ఒకరి గుండె 15 సెకన్లలో 19 సార్లు కొట్టుకుంది.", "आराम करते व्यक्ति का दिल 15 सेकंड में 19 बार धड़का।"),
        question=T("How many beats is that per minute?", "నిమిషానికి ఎన్ని సార్లు?", "यह प्रति मिनट कितनी धड़कन है?"),
        calculation=C("events_in", 19, 15, 60),
        hints=[
            T("How many 15-second parts make a minute?", "నిమిషంలో 15 సెకన్ల భాగాలు ఎన్ని?", "एक मिनट में 15 सेकंड के कितने हिस्से?"),
            T("Multiply the count by 4.", "లెక్కను 4 తో గుణించండి.", "गिनती को 4 से गुणा करें।"),
        ],
        explanation=T("19 × 4 = 76 beats per minute.", "19 × 4 = నిమిషానికి 76.", "19 × 4 = प्रति मिनट 76।"),
        misconceptions=[
            M(285, "multiplied-by-seconds", "Multiply by the number of 15-second parts, not by 15.", "15 సెకన్ల భాగాల సంఖ్యతో గుణించండి, 15 తో కాదు.", "15 से नहीं, 15 सेकंड के हिस्सों की संख्या से गुणा करें।"),
        ],
        reasoning=Reasoning(
            question=T("How is this like the fan problem?", "ఇది ఫ్యాన్ ప్రశ్న లాంటిది ఎలా?", "यह पंखे वाले सवाल जैसा कैसे है?"),
            options=[
                O("a", "A repeating rate is scaled to a new time", "పునరావృత రేటును కొత్త సమయానికి మార్చడం", "दोहराव की दर को नए समय में बदलना"),
                O("b", "Hearts spin like fans", "గుండె ఫ్యాన్‌లా తిరుగుతుంది", "दिल पंखे की तरह घूमता है"),
                O("c", "Both use electricity bills", "రెండింటికీ కరెంట్ బిల్లు", "दोनों में बिजली का बिल है"),
            ],
            correct="a",
        ),
    ),
]

ENERGY_AND_MATTER_CHALLENGES = [
    Challenge(
        id="electrical-energy-a", concept_id="electrical-energy", context_type="academic", answer_type="numeric",
        difficulty=1, min_grade=6, interests=["science", "mathematics"],
        title=T("Energy used", "వాడిన శక్తి", "खर्च हुई ऊर्जा"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A 100 W device runs for 5 hours. How much energy does it use?", "100 W పరికరం 5 గంటలు పనిచేస్తుంది. ఎంత శక్తి వాడుతుంది?", "100 W का उपकरण 5 घंटे चलता है। कितनी ऊर्जा खर्च होगी?"),
        calculation=C("energy_kwh", 100, 5), unit="kWh", unit_choices=["kWh", "Wh"],
        hints=[
            T("Energy = power × time.", "శక్తి = పవర్ × కాలం.", "ऊर्जा = शक्ति × समय।"),
            T("1000 watt-hours make 1 kWh.", "1000 వాట్-అవర్లు = 1 kWh.", "1000 वॉट-घंटे = 1 kWh।"),
        ],
        explanation=T("100 W × 5 h = 500 Wh = 0.5 kWh.", "100 W × 5 h = 500 Wh = 0.5 kWh.", "100 W × 5 h = 500 Wh = 0.5 kWh।"),
    ),
    Challenge(
        id="electrical-energy-f", concept_id="electrical-energy", context_type="familiar", answer_type="slider",
        difficulty=2, min_grade=6, interests=["science", "technology"],
        title=T("Run the fan on a budget", "బడ్జెట్‌లో ఫ్యాన్", "बजट में पंखा"),
        context=T("Example value: a ceiling fan uses 75 W.", "ఉదాహరణ విలువ: సీలింగ్ ఫ్యాన్ 75 W వాడుతుంది.", "उदाहरण मान: छत का पंखा 75 W लेता है।"),
        question=T("Slide to the number of hours that uses exactly 0.6 kWh.", "సరిగ్గా 0.6 kWh వాడే గంటల సంఖ్యకు స్లైడ్ చేయండి.", "ठीक 0.6 kWh खर्च होने वाले घंटों पर स्लाइड करें।"),
        calculation=C("hours_for_kwh", 75, 0.6), unit="h",
        slider=Slider(min=1, max=16, step=1, start=2),
        hints=[
            T("0.6 kWh is 600 Wh.", "0.6 kWh అంటే 600 Wh.", "0.6 kWh यानी 600 Wh।"),
            T("How many hours of 75 W make 600?", "75 W ఎన్ని గంటలకు 600 అవుతుంది?", "75 W कितने घंटों में 600 होगा?"),
        ],
        explanation=T("600 Wh ÷ 75 W = 8 hours.", "600 Wh ÷ 75 W = 8 గంటలు.", "600 Wh ÷ 75 W = 8 घंटे।"),
        reasoning=Reasoning(
            question=T("What would cut the fan's energy use?", "ఫ్యాన్ శక్తి వినియోగాన్ని ఏది తగ్గిస్తుంది?", "पंखे की ऊर्जा खपत कैसे घटेगी?"),
            options=[
                O("a", "Running it for fewer hours", "తక్కువ గంటలు వాడటం", "कम घंटे चलाना"),
                O("b", "Opening the switch box", "స్విచ్ బాక్స్ తెరవడం", "स्विच बॉक्स खोलना"),
                O("c", "Painting the blades", "రెక్కలకు రంగు వేయడం", "पंखुड़ियाँ रंगना"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="electrical-energy-u", concept_id="electrical-energy", context_type="unfamiliar", answer_type="numeric",
        difficulty=3, min_grade=7, interests=["shopping", "technology"],
        title=T("Six bulbs, one bill", "ఆరు బల్బులు, ఒక బిల్లు", "छह बल्ब, एक बिल"),
        context=T("Example values: six 10 W LED bulbs run 5 hours a day for 30 days. 1 unit (kWh) costs ₹8.", "ఉదాహరణ విలువలు: ఆరు 10 W LED బల్బులు రోజుకు 5 గంటల చొప్పున 30 రోజులు. 1 యూనిట్ (kWh) ₹8.", "उदाहरण मान: 10 W के छह LED बल्ब रोज़ 5 घंटे, 30 दिन। 1 यूनिट (kWh) ₹8।"),
        question=T("What do the bulbs add to the bill?", "బల్బులు బిల్లులో ఎంత కలుపుతాయి?", "बल्ब बिल में कितना जोड़ते हैं?"),
        calculation=C("bulbs_cost", 6, 10, 5, 30, 8), unit="₹",
        hints=[
            T("Find total watts first, then hours in the month.", "ముందు మొత్తం వాట్లు, తర్వాత నెలలో గంటలు కనుగొనండి.", "पहले कुल वॉट, फिर महीने के घंटे निकालें।"),
            T("60 W × 150 h = how many kWh?", "60 W × 150 h = ఎన్ని kWh?", "60 W × 150 h = कितने kWh?"),
        ],
        explanation=T("60 W × 150 h = 9000 Wh = 9 kWh, and 9 × ₹8 = ₹72.", "60 W × 150 h = 9 kWh, 9 × ₹8 = ₹72.", "60 W × 150 h = 9 kWh, और 9 × ₹8 = ₹72।"),
        misconceptions=[
            M(72000, "forgot-unit-conversion", "Change watt-hours into kWh before pricing.", "ధర లెక్కించే ముందు Wh ను kWh కి మార్చండి.", "कीमत से पहले Wh को kWh में बदलें।"),
            M(12, "missed-a-factor", "Did you count all six bulbs?", "ఆరు బల్బులనూ లెక్కించారా?", "क्या आपने सभी छह बल्ब गिने?"),
        ],
        reasoning=Reasoning(
            question=T("What does one unit on the bill mean?", "బిల్లులో ఒక యూనిట్ అంటే?", "बिल की एक यूनिट का मतलब?"),
            options=[
                O("a", "1 kilowatt-hour of energy", "1 కిలోవాట్-అవర్ శక్తి", "1 किलोवॉट-घंटा ऊर्जा"),
                O("b", "One switched-on device", "ఆన్ చేసిన ఒక పరికరం", "एक चालू उपकरण"),
                O("c", "One day of electricity", "ఒక రోజు కరెంట్", "एक दिन की बिजली"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="pressure-boiling-a", concept_id="pressure-boiling", context_type="academic", answer_type="mcq",
        difficulty=1, interests=["science"],
        title=T("Boiling point", "మరిగే స్థానం", "क्वथनांक"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("At sea level, water boils at about…", "సముద్ర మట్టంలో నీరు సుమారు ఎంత వద్ద మరుగుతుంది?", "समुद्र तल पर पानी लगभग कितने पर उबलता है?"),
        options=[Option(id=v, text=same(f"{v} °C")) for v in ("50", "80", "100", "150")],
        correct_option="100",
        hints=[T("It is the upper fixed point of the Celsius scale.", "ఇది సెల్సియస్ స్కేలు పై స్థిర బిందువు.", "यह सेल्सियस पैमाने का ऊपरी स्थिर बिंदु है।")],
        explanation=T("Water boils at about 100 °C at sea-level air pressure.", "సముద్ర మట్ట గాలి పీడనంలో నీరు సుమారు 100 °C వద్ద మరుగుతుంది.", "समुद्र तल के वायु दाब पर पानी लगभग 100 °C पर उबलता है।"),
    ),
    Challenge(
        id="pressure-boiling-f", concept_id="pressure-boiling", context_type="familiar", answer_type="prediction",
        difficulty=2, interests=["cooking", "science"],
        title=T("Why is a pressure cooker faster?", "ప్రెషర్ కుక్కర్ ఎందుకు వేగం?", "प्रेशर कुकर तेज़ क्यों है?"),
        context=T("Think about the sealed lid and the trapped steam.", "మూసిన మూత, లోపల చిక్కిన ఆవిరి గురించి ఆలోచించండి.", "बंद ढक्कन और अंदर फँसी भाप के बारे में सोचें।"),
        question=T("Predict: what happens to water inside the cooker?", "ఊహించండి: కుక్కర్‌లోని నీటికి ఏమవుతుంది?", "अनुमान लगाएँ: कुकर के अंदर पानी का क्या होता है?"),
        options=[
            O("hotter", "It boils at a higher temperature", "ఎక్కువ ఉష్ణోగ్రత వద్ద మరుగుతుంది", "वह ऊँचे तापमान पर उबलता है"),
            O("cooler", "It boils at a lower temperature", "తక్కువ ఉష్ణోగ్రత వద్ద మరుగుతుంది", "वह कम तापमान पर उबलता है"),
            O("same", "It boils at 100 °C as usual", "మామూలుగా 100 °C వద్దే", "हमेशा की तरह 100 °C पर"),
        ],
        correct_option="hotter",
        hints=[T("Trapped steam raises the pressure above the water.", "చిక్కిన ఆవిరి నీటిపై పీడనాన్ని పెంచుతుంది.", "फँसी भाप पानी पर दाब बढ़ाती है।")],
        explanation=T("Higher pressure raises the boiling point, so food cooks in hotter water and finishes sooner.", "ఎక్కువ పీడనం మరిగే స్థానాన్ని పెంచుతుంది; వేడి నీటిలో ఆహారం త్వరగా ఉడుకుతుంది.", "ज़्यादा दाब क्वथनांक बढ़ाता है, इसलिए गर्म पानी में खाना जल्दी पकता है।"),
        reasoning=Reasoning(
            question=T("What causes the change?", "మార్పుకు కారణం ఏమిటి?", "यह बदलाव किस कारण से होता है?"),
            options=[
                O("a", "Higher pressure from trapped steam", "చిక్కిన ఆవిరి వల్ల పెరిగిన పీడనం", "फँसी भाप से बढ़ा दाब"),
                O("b", "The metal adds extra heat", "లోహం అదనపు వేడి ఇస్తుంది", "धातु अतिरिक्त गर्मी देती है"),
                O("c", "The whistle cooks the food", "విజిల్ ఆహారం ఉడికిస్తుంది", "सीटी खाना पकाती है"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="pressure-boiling-u", concept_id="pressure-boiling", context_type="unfamiliar", answer_type="mcq",
        difficulty=3, interests=["nature", "cooking"],
        title=T("Rice on a mountain", "కొండపై అన్నం", "पहाड़ पर चावल"),
        context=T("A family cooks rice in an open pot at a high hill station.", "ఎత్తైన హిల్ స్టేషన్‌లో ఒక కుటుంబం తెరిచిన గిన్నెలో అన్నం వండుతోంది.", "एक परिवार ऊँचे हिल स्टेशन पर खुले बर्तन में चावल पका रहा है।"),
        question=T("Compared with the plains, the rice will…", "మైదానాలతో పోలిస్తే అన్నం…", "मैदानों की तुलना में चावल…"),
        options=[
            O("slower", "Take longer to cook", "ఉడకడానికి ఎక్కువ సమయం", "पकने में ज़्यादा समय लेगा"),
            O("faster", "Cook faster", "త్వరగా ఉడుకుతుంది", "जल्दी पकेगा"),
            O("same", "Cook in the same time", "అదే సమయం", "उतने ही समय में पकेगा"),
        ],
        correct_option="slower",
        hints=[T("Air pressure is lower high up. What does that do to boiling?", "ఎత్తులో గాలి పీడనం తక్కువ. అది మరగడాన్ని ఏం చేస్తుంది?", "ऊँचाई पर वायु दाब कम होता है। इससे उबलने पर क्या असर?")],
        explanation=T("Lower pressure means water boils below 100 °C, so cooking is slower.", "తక్కువ పీడనంలో నీరు 100 °C కంటే తక్కువకే మరుగుతుంది, వంట నెమ్మది.", "कम दाब पर पानी 100 °C से पहले उबलता है, इसलिए पकना धीमा होता है।"),
        misconceptions=[
            M("faster", "boiling-means-hotter", "Water boiling sooner does not mean it is hotter.", "త్వరగా మరగడం అంటే ఎక్కువ వేడి అని కాదు.", "जल्दी उबलने का मतलब ज़्यादा गर्म होना नहीं।"),
        ],
        reasoning=Reasoning(
            question=T("Which would help the family cook faster?", "వంట వేగవంతం చేయడానికి ఏది సహాయం?", "खाना जल्दी पकाने में क्या मदद करेगा?"),
            options=[
                O("a", "Using a pressure cooker", "ప్రెషర్ కుక్కర్ వాడటం", "प्रेशर कुकर इस्तेमाल करना"),
                O("b", "Using a wider open pot", "వెడల్పాటి తెరిచిన గిన్నె", "चौड़ा खुला बर्तन लेना"),
                O("c", "Adding more water", "మరింత నీరు పోయడం", "और पानी डालना"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="heat-transfer-a", concept_id="heat-transfer", context_type="academic", answer_type="mcq",
        difficulty=1, interests=["science"],
        title=T("Which way does heat flow?", "వేడి ఎటు ప్రవహిస్తుంది?", "ऊष्मा किधर बहती है?"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("Heat naturally flows from…", "వేడి సహజంగా ఎక్కడి నుండి ఎక్కడికి ప్రవహిస్తుంది?", "ऊष्मा स्वाभाविक रूप से बहती है…"),
        options=[
            O("hot", "A hotter object to a colder one", "వేడి వస్తువు నుండి చల్లనిదానికి", "गर्म वस्तु से ठंडी की ओर"),
            O("cold", "A colder object to a hotter one", "చల్లని వస్తువు నుండి వేడిదానికి", "ठंडी वस्तु से गर्म की ओर"),
            O("big", "A bigger object to a smaller one", "పెద్ద వస్తువు నుండి చిన్నదానికి", "बड़ी वस्तु से छोटी की ओर"),
        ],
        correct_option="hot",
        hints=[T("Think of a hot cup of tea left on a table.", "టేబుల్‌పై ఉంచిన వేడి టీ కప్పు గురించి ఆలోచించండి.", "मेज़ पर रखी गर्म चाय के बारे में सोचें।")],
        explanation=T("Without extra work, heat moves from hotter to colder.", "అదనపు పని లేకుండా వేడి వేడి నుండి చల్లనికి వెళుతుంది.", "बिना अतिरिक्त काम के ऊष्मा गर्म से ठंडे की ओर जाती है।"),
    ),
    Challenge(
        id="heat-transfer-f", concept_id="heat-transfer", context_type="familiar", answer_type="prediction",
        difficulty=2, interests=["science", "technology"],
        title=T("Can a fridge cool a room?", "ఫ్రిజ్ గదిని చల్లబరుస్తుందా?", "क्या फ़्रिज कमरा ठंडा कर सकता है?"),
        context=T("A refrigerator moves heat from inside to coils at its back. Imagine the door left open in a closed room.", "ఫ్రిజ్ లోపలి వేడిని వెనుక ఉన్న కాయిల్స్‌కు తరలిస్తుంది. మూసిన గదిలో దాని తలుపు తెరిచి ఉంచినట్లు ఊహించండి.", "फ़्रिज अंदर की गर्मी पीछे की कॉइल में पहुँचाता है। सोचें कि बंद कमरे में उसका दरवाज़ा खुला है।"),
        question=T("Predict: after a few hours the room will be…", "ఊహించండి: కొన్ని గంటల తర్వాత గది…", "अनुमान: कुछ घंटों बाद कमरा…"),
        options=[
            O("warmer", "Slightly warmer", "కొంచెం వేడిగా", "थोड़ा गर्म"),
            O("cooler", "Much cooler", "చాలా చల్లగా", "काफ़ी ठंडा"),
            O("same", "Exactly the same", "సరిగ్గా అలాగే", "बिल्कुल वैसा ही"),
        ],
        correct_option="warmer",
        hints=[T("The motor uses electricity, and that energy also ends up as heat.", "మోటారు కరెంట్ వాడుతుంది; ఆ శక్తి కూడా వేడిగా మారుతుంది.", "मोटर बिजली लेती है, और वह ऊर्जा भी गर्मी बनती है।")],
        explanation=T("The heat taken from inside is released at the back, plus heat from the motor, so the room warms.", "లోపలి వేడి వెనక్కి విడుదలవుతుంది, మోటారు వేడి కూడా చేరుతుంది; గది వేడెక్కుతుంది.", "अंदर से ली गई गर्मी पीछे निकलती है, मोटर की गर्मी भी जुड़ती है, इसलिए कमरा गर्म होता है।"),
        reasoning=Reasoning(
            question=T("Where does the heat from the food go?", "ఆహారంలోని వేడి ఎక్కడికి వెళుతుంది?", "खाने की गर्मी कहाँ जाती है?"),
            options=[
                O("a", "Out into the room through the back", "వెనుక భాగం ద్వారా గదిలోకి", "पीछे से कमरे में"),
                O("b", "It is destroyed by the fridge", "ఫ్రిజ్ దాన్ని నాశనం చేస్తుంది", "फ़्रिज उसे मिटा देता है"),
                O("c", "It turns into cold", "అది చలిగా మారుతుంది", "वह ठंडक बन जाती है"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="heat-transfer-u", concept_id="heat-transfer", context_type="unfamiliar", answer_type="mcq",
        difficulty=3, interests=["nature", "cooking", "art"],
        title=T("The cool clay pot", "చల్లని మట్టి కుండ", "ठंडा मिट्टी का घड़ा"),
        context=T("Water in a clay pot stays cooler than water in a steel pot on the same summer day.", "అదే వేసవి రోజున మట్టి కుండలోని నీరు స్టీల్ బిందెలోని నీటి కంటే చల్లగా ఉంటుంది.", "उसी गर्मी के दिन घड़े का पानी स्टील के बर्तन के पानी से ठंडा रहता है।"),
        question=T("What mainly cools the clay pot's water?", "కుండలోని నీటిని ప్రధానంగా ఏది చల్లబరుస్తుంది?", "घड़े का पानी मुख्य रूप से कैसे ठंडा होता है?"),
        options=[
            O("evap", "Water seeping out and evaporating", "బయటకు ఊరిన నీరు ఆవిరవడం", "पानी का रिसकर वाष्प बनना"),
            O("clay", "Clay is naturally freezing", "మట్టి సహజంగా చల్లనిది", "मिट्टी अपने-आप बर्फ़ीली होती है"),
            O("dark", "The dark inside of the pot", "కుండ లోపలి చీకటి", "घड़े के अंदर का अँधेरा"),
        ],
        correct_option="evap",
        hints=[T("Why does the outside of the pot feel damp?", "కుండ బయట తడిగా ఎందుకు ఉంటుంది?", "घड़े की बाहरी सतह गीली क्यों लगती है?")],
        explanation=T("Tiny pores let water evaporate from the surface, carrying heat away.", "సూక్ష్మ రంధ్రాల ద్వారా నీరు ఉపరితలంపై ఆవిరై వేడిని తీసుకుపోతుంది.", "बारीक छिद्रों से पानी सतह पर वाष्प बनता है और गर्मी साथ ले जाता है।"),
        reasoning=Reasoning(
            question=T("Which works the same way?", "ఇదే విధంగా పనిచేసేది ఏది?", "इसी तरह क्या काम करता है?"),
            options=[
                O("a", "Sweat cooling your skin", "చెమట చర్మాన్ని చల్లబరచడం", "पसीने से त्वचा ठंडी होना"),
                O("b", "A blanket keeping you warm", "దుప్పటి వెచ్చగా ఉంచడం", "कंबल से गर्म रहना"),
                O("c", "A spoon heating in tea", "టీలో చెంచా వేడెక్కడం", "चाय में चम्मच का गर्म होना"),
            ],
            correct="a",
        ),
    ),
]

FORCES_AND_LIGHT_CHALLENGES = [
    Challenge(
        id="friction-a", concept_id="friction", context_type="academic", answer_type="mcq",
        difficulty=1, interests=["science"],
        title=T("Direction of friction", "ఘర్షణ దిశ", "घर्षण की दिशा"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A book slides to the right. Friction on it acts…", "ఒక పుస్తకం కుడివైపు జారుతోంది. దానిపై ఘర్షణ దిశ…", "एक किताब दाईं ओर फिसल रही है। उस पर घर्षण…"),
        options=[
            O("left", "To the left", "ఎడమ వైపు", "बाईं ओर"),
            O("right", "To the right", "కుడి వైపు", "दाईं ओर"),
            O("up", "Upwards", "పైకి", "ऊपर की ओर"),
        ],
        correct_option="left",
        hints=[T("Friction opposes sliding.", "ఘర్షణ జారడాన్ని వ్యతిరేకిస్తుంది.", "घर्षण फिसलने का विरोध करता है।")],
        explanation=T("Friction acts opposite to the sliding direction.", "ఘర్షణ జారే దిశకు వ్యతిరేకంగా పనిచేస్తుంది.", "घर्षण फिसलने की दिशा के उलट लगता है।"),
    ),
    Challenge(
        id="friction-f", concept_id="friction", context_type="familiar", answer_type="mcq",
        difficulty=2, interests=["automobiles", "science"],
        title=T("Why do tyres have grooves?", "టైర్లకు గాడులు ఎందుకు?", "टायरों में खांचे क्यों होते हैं?"),
        context=T("Think of a rainy day.", "వర్షపు రోజు గురించి ఆలోచించండి.", "बारिश के दिन के बारे में सोचें।"),
        question=T("What do the grooves mainly help with?", "గాడులు ప్రధానంగా దేనికి సహాయం?", "खांचे मुख्य रूप से किसमें मदद करते हैं?"),
        options=[
            O("water", "Letting water escape so the tyre keeps grip", "నీరు బయటకు పోయి పట్టు నిలవడం", "पानी निकालकर पकड़ बनाए रखना"),
            O("light", "Making the tyre much lighter", "టైర్‌ను తేలిక చేయడం", "टायर को हल्का करना"),
            O("look", "Only making it look nice", "అందంగా కనిపించడం మాత్రమే", "सिर्फ़ अच्छा दिखना"),
        ],
        correct_option="water",
        hints=[T("Water between rubber and road reduces grip. Where can it go?", "రబ్బరు, రోడ్డు మధ్య నీరు పట్టు తగ్గిస్తుంది. అది ఎక్కడికి పోతుంది?", "रबर और सड़क के बीच पानी पकड़ घटाता है। वह कहाँ जाए?")],
        explanation=T("Grooves channel water away so rubber stays in contact with the road.", "గాడులు నీటిని బయటకు పంపి రబ్బరు రోడ్డును తాకేలా చేస్తాయి.", "खांचे पानी निकालते हैं ताकि रबर सड़क से लगा रहे।"),
        reasoning=Reasoning(
            question=T("A worn, smooth tyre on a wet road is…", "అరిగిన నునుపు టైర్ తడి రోడ్డుపై…", "घिसा चिकना टायर गीली सड़क पर…"),
            options=[
                O("a", "More likely to skid", "జారే అవకాశం ఎక్కువ", "ज़्यादा फिसल सकता है"),
                O("b", "Better at stopping", "బాగా ఆగుతుంది", "बेहतर रुकता है"),
                O("c", "Unaffected by water", "నీటి ప్రభావం లేదు", "पानी से अप्रभावित"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="friction-u", concept_id="friction", context_type="unfamiliar", answer_type="mcq",
        difficulty=3, interests=["sports", "art"],
        title=T("Powder on the carrom board", "క్యారమ్ బోర్డుపై పౌడర్", "कैरम बोर्ड पर पाउडर"),
        context=T("Players sprinkle fine powder on the board before a game.", "ఆటకు ముందు ఆటగాళ్ళు బోర్డుపై సన్నని పౌడర్ చల్లుతారు.", "खिलाड़ी खेल से पहले बोर्ड पर बारीक पाउडर छिड़कते हैं।"),
        question=T("Why does the powder help the coins slide?", "పౌడర్ వల్ల కాయిన్లు ఎందుకు సులభంగా జారతాయి?", "पाउडर से गोटियाँ आसानी से क्यों फिसलती हैं?"),
        options=[
            O("less", "It reduces friction", "ఘర్షణను తగ్గిస్తుంది", "घर्षण घटाता है"),
            O("more", "It increases friction", "ఘర్షణను పెంచుతుంది", "घर्षण बढ़ाता है"),
            O("push", "It pushes the coins forward", "కాయిన్లను ముందుకు నెడుతుంది", "गोटियों को आगे धकेलता है"),
        ],
        correct_option="less",
        hints=[T("The coins slide farther. What force is smaller?", "కాయిన్లు దూరం జారతాయి. ఏ బలం తగ్గింది?", "गोटियाँ दूर तक जाती हैं। कौन-सा बल घटा?")],
        explanation=T("Tiny powder grains separate the surfaces, so friction is smaller.", "చిన్న పౌడర్ రేణువులు ఉపరితలాలను వేరు చేసి ఘర్షణ తగ్గిస్తాయి.", "पाउडर के बारीक कण सतहों को अलग रखते हैं, जिससे घर्षण घटता है।"),
        reasoning=Reasoning(
            question=T("Which also reduces friction?", "ఘర్షణను తగ్గించేది ఇంకేది?", "और क्या घर्षण घटाता है?"),
            options=[
                O("a", "Oil on a cycle chain", "సైకిల్ చైన్‌కు నూనె", "साइकिल की चेन पर तेल"),
                O("b", "Rubber soles on shoes", "బూట్లకు రబ్బరు అడుగు", "जूतों के रबर तले"),
                O("c", "Sand on a slippery path", "జారే దారిపై ఇసుక", "फिसलन पर रेत"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="light-shadows-a", concept_id="light-shadows", context_type="academic", answer_type="mcq",
        difficulty=1, interests=["science"],
        title=T("How shadows form", "నీడ ఎలా ఏర్పడుతుంది", "छाया कैसे बनती है"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A shadow forms because light…", "నీడ ఎందుకు ఏర్పడుతుంది? కాంతి…", "छाया इसलिए बनती है क्योंकि प्रकाश…"),
        options=[
            O("straight", "Travels in straight lines and is blocked", "సరళరేఖలో ప్రయాణించి అడ్డుపడుతుంది", "सीधी रेखा में चलता है और रुक जाता है"),
            O("bend", "Bends around every object", "ప్రతి వస్తువు చుట్టూ వంగుతుంది", "हर वस्तु के चारों ओर मुड़ जाता है"),
            O("dark", "Turns into darkness", "చీకటిగా మారుతుంది", "अँधेरे में बदल जाता है"),
        ],
        correct_option="straight",
        hints=[T("What happens to light that hits an opaque object?", "అపారదర్శక వస్తువును తాకిన కాంతికి ఏమవుతుంది?", "अपारदर्शी वस्तु से टकराने पर प्रकाश का क्या होता है?")],
        explanation=T("Opaque objects block straight-moving light, leaving a shadow.", "సరళరేఖలో వచ్చే కాంతిని అపారదర్శక వస్తువు అడ్డుకుని నీడ ఏర్పరుస్తుంది.", "अपारदर्शी वस्तु सीधे आते प्रकाश को रोकती है, जिससे छाया बनती है।"),
    ),
    Challenge(
        id="light-shadows-f", concept_id="light-shadows", context_type="familiar", answer_type="slider",
        difficulty=2, interests=["space", "nature"],
        title=T("When is your shadow shortest?", "మీ నీడ ఎప్పుడు చిన్నది?", "आपकी छाया सबसे छोटी कब होती है?"),
        context=T("Watch the sun move across the sky. Move the slider through the day.", "సూర్యుడు ఆకాశంలో కదలడం గమనించండి. స్లైడర్‌తో రోజంతా చూడండి.", "आसमान में सूरज की चाल देखें। स्लाइडर से पूरा दिन घुमाएँ।"),
        question=T("Set the hour (24-hour clock) when your shadow is usually shortest.", "మీ నీడ సాధారణంగా చిన్నగా ఉండే సమయం (24 గంటలు) ఎంచుకోండి.", "वह घंटा (24 घंटे की घड़ी) चुनें जब छाया आम तौर पर सबसे छोटी होती है।"),
        calculation=C("midpoint", 6, 18), tolerance=0.5, unit="h",
        slider=Slider(min=6, max=18, step=1, start=8),
        hints=[T("Shadows are short when the sun is high.", "సూర్యుడు పైకి ఉన్నప్పుడు నీడలు చిన్నవి.", "सूरज ऊपर हो तो छाया छोटी होती है।")],
        explanation=T("Around midday the sun is highest, so shadows are shortest. The exact clock time varies by place.", "మధ్యాహ్నం సూర్యుడు అత్యంత ఎత్తులో ఉంటాడు కాబట్టి నీడలు చిన్నవి. ఖచ్చిత సమయం ప్రాంతాన్ని బట్టి మారుతుంది.", "दोपहर के आसपास सूरज सबसे ऊँचा होता है, इसलिए छाया सबसे छोटी। सटीक समय जगह के अनुसार बदलता है।"),
        reasoning=Reasoning(
            question=T("Why are evening shadows long?", "సాయంత్రం నీడలు పొడవుగా ఎందుకు?", "शाम की छाया लंबी क्यों होती है?"),
            options=[
                O("a", "Sunlight comes at a low angle", "సూర్యకాంతి తక్కువ కోణంలో వస్తుంది", "धूप नीचे के कोण से आती है"),
                O("b", "The sun is bigger in the evening", "సాయంత్రం సూర్యుడు పెద్దవాడు", "शाम को सूरज बड़ा होता है"),
                O("c", "Objects grow taller", "వస్తువులు పొడవవుతాయి", "वस्तुएँ लंबी हो जाती हैं"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="light-shadows-u", concept_id="light-shadows", context_type="unfamiliar", answer_type="prediction",
        difficulty=3, interests=["art", "space"],
        title=T("Shadow puppets", "నీడల బొమ్మలాట", "छाया कठपुतली"),
        context=T("A torch shines on your hand, casting a shadow on the wall. You move your hand closer to the torch.", "టార్చ్ మీ చేతిపై పడి గోడపై నీడ చేస్తుంది. మీరు చేతిని టార్చ్‌కు దగ్గరగా జరిపారు.", "टॉर्च आपके हाथ पर पड़ती है और दीवार पर छाया बनती है। आप हाथ को टॉर्च के पास लाते हैं।"),
        question=T("Predict: the shadow on the wall gets…", "ఊహించండి: గోడపై నీడ…", "अनुमान लगाएँ: दीवार पर छाया…"),
        options=[
            O("bigger", "Bigger", "పెద్దదవుతుంది", "बड़ी होगी"),
            O("smaller", "Smaller", "చిన్నదవుతుంది", "छोटी होगी"),
            O("same", "Stays the same size", "అదే పరిమాణం", "उतनी ही रहेगी"),
        ],
        correct_option="bigger",
        hints=[T("Draw straight lines from the torch past the edges of your hand.", "టార్చ్ నుండి చేతి అంచుల మీదుగా సరళరేఖలు గీయండి.", "टॉर्च से हाथ के किनारों से होकर सीधी रेखाएँ खींचें।")],
        explanation=T("Closer to the light, your hand blocks a wider spread of rays, so the shadow grows.", "కాంతికి దగ్గరగా చేయి ఎక్కువ కిరణాలను అడ్డుకుంటుంది, నీడ పెరుగుతుంది.", "प्रकाश के पास हाथ ज़्यादा फैली किरणें रोकता है, इसलिए छाया बड़ी होती है।"),
        reasoning=Reasoning(
            question=T("Which idea explains it?", "దీన్ని ఏ ఆలోచన వివరిస్తుంది?", "इसे कौन-सा विचार समझाता है?"),
            options=[
                O("a", "Light spreads out in straight lines", "కాంతి సరళరేఖల్లో విస్తరిస్తుంది", "प्रकाश सीधी रेखाओं में फैलता है"),
                O("b", "Hands get bigger near light", "కాంతి దగ్గర చేతులు పెద్దవవుతాయి", "रोशनी के पास हाथ बड़े होते हैं"),
                O("c", "Shadows are attracted to torches", "నీడలు టార్చ్ వైపు లాగబడతాయి", "छाया टॉर्च की ओर खिंचती है"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="airflow-a", concept_id="airflow", context_type="academic", answer_type="mcq",
        difficulty=1, min_grade=6, interests=["science"],
        title=T("Pressure differences", "పీడన తేడా", "दाब का अंतर"),
        context=T("Textbook check", "పాఠ్యపుస్తక ప్రశ్న", "पाठ्यपुस्तक जाँच"),
        question=T("A pressure difference pushes things from…", "పీడన తేడా వస్తువులను ఎక్కడి నుండి ఎక్కడికి నెడుతుంది?", "दाब का अंतर चीज़ों को धकेलता है…"),
        options=[
            O("high", "High pressure towards low pressure", "ఎక్కువ పీడనం నుండి తక్కువ వైపు", "अधिक दाब से कम दाब की ओर"),
            O("low", "Low pressure towards high pressure", "తక్కువ పీడనం నుండి ఎక్కువ వైపు", "कम दाब से अधिक दाब की ओर"),
            O("none", "Nowhere", "ఎటూ కాదు", "कहीं नहीं"),
        ],
        correct_option="high",
        hints=[T("Think about air rushing out of a balloon.", "బెలూన్ నుండి గాలి బయటకు రావడం గురించి ఆలోచించండి.", "गुब्बारे से निकलती हवा के बारे में सोचें।")],
        explanation=T("The push goes from higher pressure to lower pressure.", "ఎక్కువ పీడనం నుండి తక్కువ పీడనం వైపు నెట్టుతుంది.", "धक्का अधिक दाब से कम दाब की ओर लगता है।"),
    ),
    Challenge(
        id="airflow-f", concept_id="airflow", context_type="familiar", answer_type="mcq",
        difficulty=2, min_grade=6, interests=["cricket", "sports"],
        title=T("Why does a cricket ball swing?", "క్రికెట్ బంతి ఎందుకు స్వింగ్ అవుతుంది?", "क्रिकेट की गेंद स्विंग क्यों करती है?"),
        context=T("A bowler keeps one side of the ball shiny and lets the other get rough.", "బౌలర్ బంతి ఒక వైపు మెరిసేలా, మరో వైపు గరుకుగా ఉంచుతాడు.", "गेंदबाज़ गेंद का एक हिस्सा चमकदार और दूसरा खुरदरा रखता है।"),
        question=T("What makes the ball curve in the air?", "బంతి గాలిలో ఎందుకు వంగుతుంది?", "गेंद हवा में क्यों मुड़ती है?"),
        options=[
            O("air", "Air flows differently on the two sides", "రెండు వైపులా గాలి వేర్వేరుగా ప్రవహిస్తుంది", "दोनों ओर हवा अलग तरह से बहती है"),
            O("weight", "The shiny side is much heavier", "మెరిసే వైపు చాలా బరువు", "चमकदार हिस्सा बहुत भारी होता है"),
            O("sun", "Sunlight pushes the shiny side", "సూర్యకాంతి మెరిసే వైపును నెడుతుంది", "धूप चमकदार हिस्से को धकेलती है"),
        ],
        correct_option="air",
        hints=[T("The two surfaces are different. How would air move over each?", "రెండు ఉపరితలాలు వేరు. గాలి వాటిపై ఎలా కదులుతుంది?", "दोनों सतहें अलग हैं। हवा उन पर कैसे चलेगी?")],
        explanation=T("The seam and the rough side disturb airflow differently, creating a pressure difference that pushes the ball sideways.", "సీమ్, గరుకు వైపు గాలి ప్రవాహాన్ని వేర్వేరుగా మారుస్తాయి; పీడన తేడా బంతిని పక్కకు నెడుతుంది.", "सीम और खुरदरी सतह हवा के बहाव को अलग-अलग बदलती हैं; दाब का अंतर गेंद को बगल में धकेलता है।"),
        reasoning=Reasoning(
            question=T("Which way is the ball pushed?", "బంతి ఏ వైపు నెట్టబడుతుంది?", "गेंद किस ओर धकेली जाती है?"),
            options=[
                O("a", "Towards the lower-pressure side", "తక్కువ పీడనం ఉన్న వైపు", "कम दाब वाली ओर"),
                O("b", "Towards the higher-pressure side", "ఎక్కువ పీడనం ఉన్న వైపు", "अधिक दाब वाली ओर"),
                O("c", "Straight back to the bowler", "నేరుగా బౌలర్ వైపు", "सीधे गेंदबाज़ की ओर"),
            ],
            correct="a",
        ),
    ),
    Challenge(
        id="airflow-u", concept_id="airflow", context_type="unfamiliar", answer_type="prediction",
        difficulty=3, min_grade=6, interests=["science", "art"],
        title=T("Two balloons and one puff", "రెండు బెలూన్లు, ఒక ఊదు", "दो गुब्बारे, एक फूँक"),
        context=T("Two balloons hang on threads, a few centimetres apart. You blow gently between them.", "రెండు బెలూన్లు దారాలకు కొన్ని సెంటీమీటర్ల దూరంలో వేలాడుతున్నాయి. వాటి మధ్య మెల్లగా ఊదుతారు.", "दो गुब्बारे धागों से कुछ सेंटीमीटर दूर लटके हैं। आप उनके बीच धीरे से फूँकते हैं।"),
        question=T("Predict: the balloons will…", "ఊహించండి: బెలూన్లు…", "अनुमान लगाएँ: गुब्बारे…"),
        options=[
            O("together", "Move towards each other", "ఒకదానికొకటి దగ్గరవుతాయి", "एक-दूसरे के पास आएँगे"),
            O("apart", "Fly apart", "దూరమవుతాయి", "दूर हो जाएँगे"),
            O("still", "Stay still", "కదలవు", "स्थिर रहेंगे"),
        ],
        correct_option="together",
        hints=[T("Fast-moving air between them has lower pressure.", "వాటి మధ్య వేగంగా కదిలే గాలికి తక్కువ పీడనం.", "उनके बीच तेज़ बहती हवा का दाब कम होता है।")],
        explanation=T("Moving air between them lowers the pressure there, and the outside air pushes them together.", "మధ్యలో కదిలే గాలి పీడనం తగ్గిస్తుంది; బయటి గాలి వాటిని దగ్గరకు నెడుతుంది.", "बीच की बहती हवा दाब घटाती है, और बाहर की हवा उन्हें पास धकेलती है।"),
        misconceptions=[
            M("apart", "air-pushes-apart", "It feels natural, but think about the pressure between them.", "అలా అనిపిస్తుంది, కానీ వాటి మధ్య పీడనం గురించి ఆలోచించండి.", "ऐसा लगता है, पर उनके बीच के दाब पर सोचें।"),
        ],
        reasoning=Reasoning(
            question=T("Which everyday effect uses the same idea?", "అదే ఆలోచన వాడే నిత్యజీవిత ప్రభావం?", "रोज़मर्रा में यही विचार कहाँ दिखता है?"),
            options=[
                O("a", "A swinging cricket ball", "స్వింగ్ అయ్యే క్రికెట్ బంతి", "स्विंग करती क्रिकेट गेंद"),
                O("b", "A magnet picking up pins", "అయస్కాంతం పిన్నులను లాగడం", "चुंबक का पिन उठाना"),
                O("c", "Ice melting in a glass", "గ్లాసులో మంచు కరగడం", "गिलास में बर्फ़ पिघलना"),
            ],
            correct="a",
        ),
    ),
]

CHALLENGES = (
    UNIT_RATE_CHALLENGES
    + PERCENTAGE_CHALLENGES
    + MEASUREMENT_CHALLENGES
    + ENERGY_AND_MATTER_CHALLENGES
    + FORCES_AND_LIGHT_CHALLENGES
)

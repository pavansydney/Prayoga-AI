"""Safe, at-home practical missions. None use flames, mains electricity, roads, climbing or sharp tools."""

from app.content.schema import Mission, MissionField, Option, T


def number(id: str, en: str, te: str, hi: str) -> MissionField:
    return MissionField(id=id, kind="number", label=T(en, te, hi))


def text(id: str, en: str, te: str, hi: str) -> MissionField:
    return MissionField(id=id, kind="text", label=T(en, te, hi))


MISSIONS = [
    Mission(
        id="notebook-diagonal", concept_id="pythagoras", difficulty=2, minutes=10,
        title=T("Notebook diagonal detective", "నోట్‌బుక్ కర్ణం పరిశోధన", "कॉपी का विकर्ण खोजो"),
        objective=T("Check Pythagoras on a real rectangle.", "నిజమైన దీర్ఘచతురస్రంపై పైథాగరస్ పరీక్షించడం.", "असली आयत पर पाइथागोरस को जाँचना।"),
        materials=[T("A notebook", "ఒక నోట్‌బుక్", "एक कॉपी"), T("A ruler", "ఒక స్కేలు", "एक स्केल")],
        instructions=[
            T("Measure the width and height of the cover in cm.", "కవర్ వెడల్పు, ఎత్తు cm లో కొలవండి.", "कवर की चौड़ाई और ऊँचाई cm में नापें।"),
            T("Predict the diagonal using Pythagoras.", "పైథాగరస్‌తో కర్ణాన్ని ఊహించండి.", "पाइथागोरस से विकर्ण का अनुमान लगाएँ।"),
            T("Now measure the diagonal with the ruler.", "ఇప్పుడు స్కేలుతో కర్ణం కొలవండి.", "अब स्केल से विकर्ण नापें।"),
        ],
        safety=T("Use a ruler, not sharp tools.", "పదునైన వస్తువులు కాక స్కేలు వాడండి.", "नुकीली चीज़ नहीं, स्केल इस्तेमाल करें।"),
        observations=T("Your measured diagonal should be close to your prediction.", "కొలిచిన కర్ణం మీ అంచనాకు దగ్గరగా ఉండాలి.", "नापा हुआ विकर्ण अनुमान के करीब होना चाहिए।"),
        submission=T("Enter all three measurements in cm.", "మూడు కొలతలూ cm లో ఇవ్వండి.", "तीनों माप cm में लिखें।"),
        criteria=[T("Diagonal within 5% of √(width² + height²)", "కర్ణం √(వెడల్పు² + ఎత్తు²) కి 5% లోపు", "विकर्ण √(चौड़ाई² + ऊँचाई²) से 5% के भीतर")],
        fields=[
            number("width", "Width (cm)", "వెడల్పు (cm)", "चौड़ाई (cm)"),
            number("height", "Height (cm)", "ఎత్తు (cm)", "ऊँचाई (cm)"),
            number("diagonal", "Measured diagonal (cm)", "కొలిచిన కర్ణం (cm)", "नापा हुआ विकर्ण (cm)"),
        ],
        verifier="diagonal",
    ),
    Mission(
        id="value-detective", concept_id="unit-rates", difficulty=2, minutes=10,
        title=T("Value detective at home", "ఇంట్లో విలువ పరిశోధకుడు", "घर पर किफ़ायत जासूस"),
        objective=T("Compare two real packs by unit price.", "రెండు నిజమైన ప్యాక్‌లను యూనిట్ ధరతో పోల్చడం.", "दो असली पैक की इकाई कीमत से तुलना।"),
        materials=[T("Two packs of the same kind of item, with prices", "ధరలు ఉన్న ఒకే రకం వస్తువు రెండు ప్యాక్‌లు", "कीमत वाले एक ही चीज़ के दो पैक")],
        instructions=[
            T("Note each pack's price and quantity (same unit).", "ప్రతి ప్యాక్ ధర, పరిమాణం (ఒకే యూనిట్) రాయండి.", "हर पैक की कीमत और मात्रा (एक ही इकाई) लिखें।"),
            T("Decide which pack gives more for each rupee.", "ప్రతి రూపాయికి ఎక్కువ ఇచ్చే ప్యాక్ నిర్ణయించండి.", "तय करें कौन-सा पैक हर रुपये में ज़्यादा देता है।"),
        ],
        safety=T("Ask a grown-up before handling packs; do not open food.", "ప్యాక్‌లు తీసే ముందు పెద్దలను అడగండి; ఆహారం తెరవవద్దు.", "पैक छूने से पहले बड़ों से पूछें; खाना न खोलें।"),
        observations=T("The bigger pack is not always the better value.", "పెద్ద ప్యాక్ ఎప్పుడూ లాభదాయకం కాదు.", "बड़ा पैक हमेशा सस्ता नहीं होता।"),
        submission=T("Enter prices and quantities, then pick the better value.", "ధరలు, పరిమాణాలు ఇచ్చి లాభదాయకమైనది ఎంచుకోండి.", "कीमत और मात्रा भरें, फिर किफ़ायती चुनें।"),
        criteria=[T("The chosen pack has the lower unit price", "ఎంచుకున్న ప్యాక్ యూనిట్ ధర తక్కువ", "चुने पैक की इकाई कीमत कम हो")],
        fields=[
            number("price_a", "Pack A price (₹)", "ప్యాక్ A ధర (₹)", "पैक A कीमत (₹)"),
            number("qty_a", "Pack A quantity", "ప్యాక్ A పరిమాణం", "पैक A मात्रा"),
            number("price_b", "Pack B price (₹)", "ప్యాక్ B ధర (₹)", "पैक B कीमत (₹)"),
            number("qty_b", "Pack B quantity", "ప్యాక్ B పరిమాణం", "पैक B मात्रा"),
            MissionField(
                id="choice", kind="choice", label=T("Better value", "లాభదాయకం", "किफ़ायती"),
                options=[
                    Option(id="a", text=T("Pack A", "ప్యాక్ A", "पैक A")),
                    Option(id="b", text=T("Pack B", "ప్యాక్ B", "पैक B")),
                    Option(id="same", text=T("Same value", "సమానం", "बराबर")),
                ],
            ),
        ],
        verifier="better_value",
    ),
    Mission(
        id="plate-pi", concept_id="circle-area", difficulty=2, minutes=12,
        title=T("Find π on a plate", "ప్లేట్‌పై π కనుగొనండి", "थाली पर π खोजो"),
        objective=T("Discover how circumference and diameter are related.", "చుట్టుకొలత, వ్యాసం సంబంధం కనుగొనడం.", "परिधि और व्यास का संबंध खोजना।"),
        materials=[T("A round plate", "గుండ్రని ప్లేట్", "गोल थाली"), T("A string and ruler", "దారం, స్కేలు", "धागा और स्केल")],
        instructions=[
            T("Measure the widest distance across the plate.", "ప్లేట్ అడ్డంగా అతి పెద్ద దూరం కొలవండి.", "थाली के आर-पार सबसे लंबी दूरी नापें।"),
            T("Wrap string once around the rim and measure the string.", "అంచు చుట్టూ దారం ఒకసారి చుట్టి కొలవండి.", "किनारे पर धागा एक बार लपेटकर नापें।"),
        ],
        safety=T("Use an unbreakable plate and keep string away from your neck.", "పగలని ప్లేట్ వాడండి; దారం మెడకు దూరంగా ఉంచండి.", "न टूटने वाली थाली लें; धागा गले से दूर रखें।"),
        observations=T("Circumference ÷ diameter is a little over 3.", "చుట్టుకొలత ÷ వ్యాసం 3 కంటే కొంచెం ఎక్కువ.", "परिधि ÷ व्यास 3 से थोड़ा ज़्यादा होता है।"),
        submission=T("Enter the diameter and circumference in cm.", "వ్యాసం, చుట్టుకొలత cm లో ఇవ్వండి.", "व्यास और परिधि cm में लिखें।"),
        criteria=[T("Your ratio is within 8% of π", "మీ నిష్పత్తి π కి 8% లోపు", "आपका अनुपात π से 8% के भीतर")],
        fields=[
            number("diameter", "Diameter (cm)", "వ్యాసం (cm)", "व्यास (cm)"),
            number("circumference", "Around the rim (cm)", "అంచు చుట్టూ (cm)", "किनारे की लंबाई (cm)"),
        ],
        verifier="pi_ratio",
    ),
    Mission(
        id="discount-detective", concept_id="percentages", difficulty=1, minutes=8,
        title=T("Discount detective", "తగ్గింపు పరిశోధకుడు", "छूट जासूस"),
        objective=T("Calculate a real or advertised discount yourself.", "నిజమైన లేదా ప్రకటనలోని తగ్గింపు మీరే లెక్కించడం.", "असली या विज्ञापन वाली छूट खुद निकालना।"),
        materials=[T("Any offer from a flyer or package", "ఏదైనా ఆఫర్ కాగితం లేదా ప్యాకెట్", "किसी पर्चे या पैकेट का ऑफ़र")],
        instructions=[
            T("Write the original price and the discount percentage.", "అసలు ధర, తగ్గింపు శాతం రాయండి.", "मूल कीमत और छूट प्रतिशत लिखें।"),
            T("Work out the price you would pay.", "మీరు చెల్లించాల్సిన ధర లెక్కించండి.", "चुकाई जाने वाली कीमत निकालें।"),
        ],
        safety=T("Use printed offers at home; no need to go out alone.", "ఇంట్లోని ఆఫర్ కాగితాలు వాడండి; ఒంటరిగా బయటకు వెళ్లనవసరం లేదు.", "घर पर छपे ऑफ़र लें; अकेले बाहर जाने की ज़रूरत नहीं।"),
        observations=T("A bigger percentage saves more on a bigger price.", "ధర పెద్దదైతే అదే శాతం ఎక్కువ ఆదా.", "बड़ी कीमत पर वही प्रतिशत ज़्यादा बचत देता है।"),
        submission=T("Enter the price, discount and your final price.", "ధర, తగ్గింపు, మీ చివరి ధర ఇవ్వండి.", "कीमत, छूट और अपनी अंतिम कीमत भरें।"),
        criteria=[T("Final price = price × (100 − discount) ÷ 100", "చివరి ధర = ధర × (100 − తగ్గింపు) ÷ 100", "अंतिम कीमत = कीमत × (100 − छूट) ÷ 100")],
        fields=[
            number("price", "Original price (₹)", "అసలు ధర (₹)", "मूल कीमत (₹)"),
            number("discount", "Discount (%)", "తగ్గింపు (%)", "छूट (%)"),
            number("final", "Your final price (₹)", "మీ చివరి ధర (₹)", "आपकी अंतिम कीमत (₹)"),
        ],
        verifier="discount",
    ),
    Mission(
        id="steady-beat", concept_id="rotation", difficulty=1, minutes=5,
        title=T("Your steady beat", "మీ స్థిర తాళం", "आपकी स्थिर ताल"),
        objective=T("Turn a short count into a per-minute frequency.", "తక్కువ సమయ లెక్కను నిమిషపు పౌనఃపున్యంగా మార్చడం.", "छोटी गिनती को प्रति मिनट आवृत्ति में बदलना।"),
        materials=[T("A clock with seconds", "సెకన్లు చూపే గడియారం", "सेकंड वाली घड़ी")],
        instructions=[
            T("Tap your hand on a table at a comfortable steady beat.", "టేబుల్‌పై సౌకర్యవంతమైన స్థిర తాళంతో తట్టండి.", "मेज़ पर आरामदायक स्थिर ताल से थपथपाएँ।"),
            T("Count the taps for 15 seconds, then work out taps per minute.", "15 సెకన్ల తట్టులు లెక్కించి, నిమిషానికి ఎన్నో కనుగొనండి.", "15 सेकंड की थपकियाँ गिनें, फिर प्रति मिनट निकालें।"),
        ],
        safety=T("Tap gently.", "మెల్లగా తట్టండి.", "धीरे से थपथपाएँ।"),
        observations=T("A steady beat scales by 4 from 15 seconds to a minute.", "స్థిర తాళం 15 సెకన్ల నుండి నిమిషానికి 4 రెట్లు.", "स्थिर ताल 15 सेकंड से एक मिनट में 4 गुना होती है।"),
        submission=T("Enter your 15-second count and per-minute rate.", "15 సెకన్ల లెక్క, నిమిషపు రేటు ఇవ్వండి.", "15 सेकंड की गिनती और प्रति मिनट दर भरें।"),
        criteria=[T("Per-minute rate = 15-second count × 4", "నిమిషపు రేటు = 15 సెకన్ల లెక్క × 4", "प्रति मिनट दर = 15 सेकंड की गिनती × 4")],
        fields=[
            number("count", "Taps in 15 s", "15 సె. లో తట్టులు", "15 से. में थपकियाँ"),
            number("per_minute", "Taps per minute", "నిమిషానికి", "प्रति मिनट"),
        ],
        verifier="per_minute",
    ),
    Mission(
        id="shadow-tracker", concept_id="light-shadows", difficulty=1, minutes=15,
        title=T("Shadow tracker", "నీడల పరిశీలకుడు", "छाया खोजी"),
        objective=T("Observe how a shadow changes over time.", "కాలంతో నీడ ఎలా మారుతుందో గమనించడం.", "समय के साथ छाया का बदलना देखना।"),
        materials=[T("A pencil standing in clay or a cup", "కప్పు లేదా మట్టిలో నిలబెట్టిన పెన్సిల్", "कप या मिट्टी में खड़ी पेंसिल"), T("Paper", "కాగితం", "कागज़")],
        instructions=[
            T("Place the pencil near a sunny window and mark its shadow tip.", "ఎండ పడే కిటికీ దగ్గర పెన్సిల్ పెట్టి నీడ కొనను గుర్తించండి.", "धूप वाली खिड़की के पास पेंसिल रखें और छाया का सिरा निशान करें।"),
            T("Mark it again after an hour.", "గంట తర్వాత మళ్ళీ గుర్తించండి.", "एक घंटे बाद फिर निशान लगाएँ।"),
        ],
        safety=T("Never look directly at the sun.", "సూర్యుడిని నేరుగా ఎప్పుడూ చూడవద్దు.", "सूरज को कभी सीधे न देखें।"),
        observations=T("The shadow tip moves and its length changes.", "నీడ కొన కదులుతుంది, పొడవు మారుతుంది.", "छाया का सिरा खिसकता है और लंबाई बदलती है।"),
        submission=T("Describe what changed and why you think it happened.", "ఏం మారిందో, ఎందుకో మీ మాటల్లో రాయండి.", "क्या बदला और क्यों, अपने शब्दों में लिखें।"),
        criteria=[
            T("Mentions the direction or length change", "దిశ లేదా పొడవు మార్పు ప్రస్తావన", "दिशा या लंबाई के बदलाव का ज़िक्र"),
            T("Links it to the sun's apparent movement", "సూర్యుడి కదలికతో సంబంధం", "सूरज की चाल से संबंध"),
        ],
        fields=[text("observation", "What did you observe?", "మీరు ఏం గమనించారు?", "आपने क्या देखा?")],
        verifier="self_review",
    ),
]

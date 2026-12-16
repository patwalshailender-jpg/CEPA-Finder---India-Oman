"""Writes data/documents.csv: which document applies to which HS code, with its source.

status "official" = stated in the CEPA text or on a government page that was read for this build.
status "confirm"  = common practice or a secondary guide; the user must confirm it with the authority.
Edit this list to add or change a rule, then run:  python tools/build_docs.py
"""
from __future__ import annotations

import csv
from pathlib import Path

URL_8A = "https://www.commerce.gov.in/wp-content/uploads/2025/12/20.-ANNEX-8A-Schedule-of-Specific-Commitments-of-India-on-Trade-in-Services.pdf"
OUT = Path(__file__).resolve().parents[1] / "data" / "documents.csv"

CH3 = "https://www.commerce.gov.in/files/2025-12/7.-Chapter-3-Rules-Of-Origin.pdf"
FTP = "https://content.dgft.gov.in/Website/Chapter_2_Revised_FTP_v1.2.2.pdf"
TN06 = "https://content.dgft.gov.in/Website/dgftprod/84d3046a-9902-41dc-b165-968ecefea6e7/tn%203%20%281%29.pdf"
BAYAN = "https://www.customs.gov.om/en/business-services/procedural_services/request-to-apply-a-custom-declaration"
GCC = "https://www.customs.gov.om/media/gu0p51wd/unified-guide-for-customs-procedures-at-fpoe.pdf"
NSWS = "https://www.nsws.gov.in/portal/approval-details/ministry-of-commerce-and-industry/department-of-commerce/registration-cum-membership-certificate-rcmc-apeda"
RCAC = "https://apeda.gov.in/FAQs_Related_RCAC"
EIC = "https://www.commerce.gov.in/files/2025-12/12.-Annex-4A-Export-Inspection-Council-Certification.pdf"
HALAL = "https://www.commerce.gov.in/files/2025-12/15.-Annex-5B-Mutual-Recognition-of-Halal-Certification.pdf"
USG = "https://www.trade.gov/country-commercial-guides/oman-import-requirements-documentation"
PQ = "https://ppqs.gov.in/divisions/plant-quarantine/import-export-procedure"
MOH = "https://moh.gov.om/en/services/businesses/drug-safety-center/request-for-registration-of-pharmaceutical-product"
PIB = "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2267513"
CAROTAR = ("https://taxinformation.cbic.gov.in/content/html/tax_repository/customs/rules/customs_administration_of_rules_of_origin_under_trade_agreements_rules_2020/"
           "documents/customs_administration_of_rules_of_origin_under_trade_agreements_rules_2020_21_september_2020.html")
ICES = "https://chennaicustoms.gov.in/wp-content/uploads/2026/08/ICES-Advisory-33_2026-Implementation-of-India-Oman-CEPA-in-Customs-EDI-Systems-%E2%80%93-reg.pdf"
TRQ = "https://apeda.gov.in/sites/default/files/dgft_public_notice/Public_Notice_20_2026_27.pdf"
SIMS = "https://sims.steel.gov.in/"
NFM = "https://content.dgft.gov.in/Website/dgftprod/449397ee-ca25-4243-a1ab-d87b49e6d347/english_0005.pdf"
CIMS = "http://imports.coal.gov.in/CIMS/public/home"
ITCHS = "https://www.dgft.gov.in/CP?opt=itchs-import-export"
OMREQ = "https://customs.gov.om/en/search-import-and-export-requirements/"

FOOD = "02 03 04 07 08 09 10 11 15 16 17 18 19 20 21 22"
rows: list[dict] = []


def add(direction, match, stage, en, hi, ar, by, note, status, url, when=""):
    rows.append(dict(direction=direction, match=match, stage=stage, doc_en=en, doc_hi=hi, doc_ar=ar, issued_by=by,
                     note_en=note, status=status, source_url=url, when=when))


# ---------------- both directions: the CEPA claim itself ----------------
add("BOTH", "", "origin", "CEPA Certificate of Origin (needed to claim the CEPA rate)", "सीईपीए मूल प्रमाणपत्र (सीईपीए दर के लिए आवश्यक)",
    "شهادة المنشأ بموجب الاتفاقية (لازمة للمطالبة بمعدل الاتفاقية)", "Designated issuing authority of the exporting country",
    "Format of Annex 3C, in English. Valid 12 months, for one import declaration. Mention third-party invoicing in box 7 if it applies.", "official", CH3)
add("BOTH", "", "origin", "Origin working papers (cost sheet, material list, supplier invoices)", "मूल संबंधी कार्य-पत्र (लागत पत्रक, सामग्री सूची, आपूर्तिकर्ता बीजक)",
    "مستندات إثبات المنشأ (كشف التكلفة وقائمة المواد وفواتير الموردين)", "Exporter / producer",
    "Keep for at least 5 years from the certificate date or export date.", "official", CH3)

# ---------------- India -> Oman ----------------
add("IN-OM", "", "export", "Importer Exporter Code (IEC)", "आयातक निर्यातक कोड (IEC)", "رمز المستورد والمصدر (IEC)", "DGFT", "Exporter must hold an active IEC.", "official", FTP)
add("IN-OM", "", "export", "Commercial invoice cum packing list", "वाणिज्यिक बीजक सह पैकिंग सूची", "الفاتورة التجارية وقائمة التعبئة", "Exporter",
    "Mandatory export document (FTP para 2.06). Show the HS code and country of origin.", "official", FTP)
add("IN-OM", "", "export", "Shipping Bill / Bill of Export", "शिपिंग बिल / निर्यात बिल", "بيان التصدير (Shipping Bill)", "Exporter or customs broker on ICEGATE",
    "Mandatory export document (FTP para 2.06).", "official", FTP)
add("IN-OM", "", "export", "Bill of Lading / Airway Bill", "बिल ऑफ लेडिंग / एयरवे बिल", "بوليصة الشحن البحري أو الجوي", "Carrier", "Transport document.", "official", FTP)
add("IN-OM", "", "origin", "Apply for the e-Certificate of Origin: 'India Oman CEPA (Agency Issued)' on trade.gov.in", "trade.gov.in पर ई-मूल प्रमाणपत्र हेतु आवेदन: 'India Oman CEPA (Agency Issued)'",
    "طلب شهادة المنشأ الإلكترونية عبر trade.gov.in: ‏'India Oman CEPA (Agency Issued)'", "Authorised agency via Trade Connect ePlatform",
    "Login with DGFT credentials and a digital signature. The system issues an electronic copy with QR code.", "official", TN06)
add("IN-OM", "", "import", "Bayan customs declaration", "बयान सीमा शुल्क घोषणा", "البيان الجمركي (نظام بيان)", "Omani importer / clearing agent",
    "Attach invoice, certificate of origin and any permit.", "official", BAYAN)
add("IN-OM", "", "import", "Detailed invoice, bill of lading or airway bill, packing list with HS codes", "विस्तृत बीजक, बिल ऑफ लेडिंग/एयरवे बिल, एचएस कोड सहित पैकिंग सूची",
    "فاتورة تفصيلية وبوليصة الشحن وقائمة التعبئة مع رموز النظام المنسق", "Exporter, filed by Omani importer",
    "GCC unified guide for first points of entry. Delivery order may be requested.", "official", GCC)
add("IN-OM", "", "import", "Check Oman's product-specific import requirement and permit", "ओमान की उत्पाद-विशेष आयात शर्त और परमिट जाँचें",
    "تحقق من متطلبات وتصاريح الاستيراد الخاصة بالمنتج في عُمان", "Oman Customs requirement search", "Search the exact goods before shipping.", "official", OMREQ)

add("IN-OM", "02 04 06 07 08 10 11 1202 1211 1302 17 18 19 20 22", "export", "APEDA registration (RCMC), if the item is an APEDA scheduled product",
    "APEDA पंजीकरण (RCMC), यदि वस्तु APEDA अनुसूचित उत्पाद है", "التسجيل لدى APEDA (شهادة RCMC) للمنتجات المجدولة", "APEDA via DGFT portal",
    "Apply within one month of first export; valid 5 years.", "official", NSWS)
add("IN-OM", "1006", "export", "APEDA Registration-cum-Allocation Certificate (RCAC) for each rice contract", "हर चावल अनुबंध के लिए APEDA RCAC",
    "شهادة التسجيل والتخصيص RCAC من APEDA لكل عقد أرز", "APEDA", "Basmati and non-basmati. Valid 45 days; one destination and port per certificate.", "official", RCAC)
add("IN-OM", "0904 0905 0906 0907 0908 0909 0910", "export", "Spices Board registration (CRES)", "मसाला बोर्ड पंजीकरण (CRES)", "تسجيل مجلس التوابل (CRES)",
    "Spices Board India", "Needed before first export of scheduled spices.", "confirm", "https://www.indianspices.com")
add("IN-OM", "03 1604 1605 0401 0402 0403 0404 0405 0406 0407 0408 0409 0207 1602 07 08 2001 2008 2009 0504 0506 2309 3503 090411", "export",
    "Export Inspection Council (EIC) health certificate, if the product is on the Annex 4A list", "निर्यात निरीक्षण परिषद (EIC) प्रमाणपत्र, यदि उत्पाद अनुबंध 4A सूची में है",
    "شهادة مجلس فحص الصادرات (EIC) إذا كان المنتج ضمن قائمة الملحق 4A", "EIC / Export Inspection Agency",
    "Listed: fish, milk, egg, honey, fruit and vegetable products, animal casings, bones/gelatine, feed additives, poultry meat, black pepper. Oman accepts these certificates.", "official", EIC)
add("IN-OM", "02 16 1501 1502", "export", "Halal certificate from an accredited Halal Certification Body", "मान्यता प्राप्त निकाय से हलाल प्रमाणपत्र",
    "شهادة حلال من جهة اعتماد معتمدة", "Accredited Halal body (India: APEDA is competent authority)", "Mutual recognition under Annex 5B. Oman requires halal certificates for meat.", "official", HALAL)
add("IN-OM", "01 02 03 04 16 23", "import", "Oman import permit and veterinary / health certificate", "ओमान आयात परमिट और पशु-चिकित्सा/स्वास्थ्य प्रमाणपत्र",
    "تصريح استيراد وشهادة صحية بيطرية", "MAFWR Oman; Indian veterinary authority", "For live animals, meat, eggs, dairy, fish and feeds.", "confirm", USG)
add("IN-OM", "06 07 08 10 12", "export", "Phytosanitary Certificate (and Oman prior permission for plants and seeds)", "पादप-स्वच्छता प्रमाणपत्र (पौधे/बीज हेतु ओमान की पूर्व अनुमति)",
    "شهادة الصحة النباتية (وإذن مسبق للنباتات والبذور)", "Plant Quarantine India (PQMS)", "Apply online well before shipment.", "official", PQ)
add("IN-OM", FOOD, "import", "Food safety check and labelling in Arabic (or Arabic and English)", "खाद्य सुरक्षा जाँच और अरबी (या अरबी-अंग्रेज़ी) लेबल",
    "فحص سلامة الغذاء ووضع بطاقة بالعربية (أو العربية والإنجليزية)", "Food Safety and Quality Centre, Oman", "Imports are assessed against GCC and Codex standards.", "confirm", USG)
add("IN-OM", "30", "import", "Ministry of Health (Drug Safety Center) product registration / marketing authorisation", "ओमान स्वास्थ्य मंत्रालय (ड्रग सेफ्टी सेंटर) पंजीकरण",
    "تسجيل المستحضر لدى مركز سلامة الدواء بوزارة الصحة", "MoH Oman, usually via a local agent",
    "eCTD dossier. CEPA: 90-day authorisation without inspection for products approved by USFDA, EMA, UK MHRA or TGA.", "official", MOH)
add("IN-OM", "33", "import", "Conformity certificate and labelling for cosmetics / personal care", "सौंदर्य प्रसाधन हेतु अनुरूपता प्रमाणपत्र और लेबल",
    "شهادة مطابقة وبطاقة بيان لمستحضرات التجميل", "Third-party conformity body (GSO 1943)", "", "confirm", USG)
add("IN-OM", "2203 2204 2205 2206 2207 2208 93 36", "import", "Special licence (alcohol, arms, ammunition, explosives)", "विशेष लाइसेंस (मदिरा, शस्त्र, विस्फोटक)",
    "ترخيص خاص (كحول، أسلحة، متفجرات)", "Competent authority, Oman", "", "confirm", USG)
add("IN-OM", "28 29 36 38", "import", "Chemical permit where the chemical is controlled; give CAS / hazard codes", "नियंत्रित रसायन हेतु परमिट; खतरा कोड दें",
    "تصريح كيماويات للمواد المقيدة مع رموز الخطورة", "Oman authorities via Bayan", "", "confirm", OMREQ)
add("IN-OM", "1701", "export", "Check India's sugar export policy before contracting", "अनुबंध से पहले भारत की चीनी निर्यात नीति जाँचें", "تحقق من سياسة تصدير السكر في الهند",
    "DGFT", "Sugar export has been restricted or prohibited in 2026.", "confirm", ITCHS)

add("IN-OM", "", "export", "Check India's export policy for the HS code (free, restricted, prohibited, SCOMET)", "एचएस कोड के लिए भारत की निर्यात नीति जाँचें",
    "تحقق من سياسة التصدير الهندية للرمز", "DGFT ITC(HS), Schedule 2", "A CEPA rate does not remove an export control.", "official", ITCHS)

# ---------------- Oman -> India ----------------
add("OM-IN", "", "import", "Check India's import policy for the HS code (free, restricted, prohibited, state trading)", "एचएस कोड के लिए भारत की आयात नीति जाँचें",
    "تحقق من سياسة الاستيراد الهندية للرمز", "DGFT ITC(HS), Schedule 1", "A CEPA rate does not remove an import control.", "official", ITCHS)
add("OM-IN", "310210", "import", "Urea: confirm the state-trading (canalised) import route before contracting", "यूरिया: राज्य व्यापार (कैनालाइज़्ड) आयात मार्ग की पुष्टि करें",
    "اليوريا: تأكد من مسار الاستيراد عبر الجهات الحكومية", "DGFT / Department of Fertilizers", "", "confirm", ITCHS)
add("OM-IN", "", "export", "Oman export declaration and commercial invoice cum packing list", "ओमान निर्यात घोषणा तथा बीजक सह पैकिंग सूची",
    "بيان التصدير العُماني والفاتورة التجارية وقائمة التعبئة", "Omani exporter (Bayan)", "", "confirm", BAYAN)
add("OM-IN", "", "import", "Bill of Entry with the CEPA claim and certificate of origin number and date", "सीईपीए दावे और मूल प्रमाणपत्र संख्या-तिथि सहित बिल ऑफ एंट्री",
    "بيان الاستيراد الهندي مع المطالبة ورقم وتاريخ شهادة المنشأ", "Indian importer / customs broker on ICEGATE",
    "Quote Notification 20/2026-Customs. ICEGATE info type ORC, COO, OM; supporting document code 861020.", "official", ICES)
add("OM-IN", "", "import", "Commercial invoice cum packing list; Bill of Lading / Airway Bill", "वाणिज्यिक बीजक सह पैकिंग सूची; बिल ऑफ लेडिंग/एयरवे बिल",
    "الفاتورة التجارية وقائمة التعبئة وبوليصة الشحن", "Exporter and carrier", "Mandatory import documents (FTP para 2.06).", "official", FTP)
add("OM-IN", "", "import", "Importer Exporter Code (IEC)", "आयातक निर्यातक कोड (IEC)", "رمز المستورد والمصدر (IEC)", "DGFT", "", "official", FTP)
add("OM-IN", "", "origin", "CAROTAR Form I origin information held by the importer", "आयातक के पास CAROTAR प्रपत्र-I मूल जानकारी",
    "معلومات المنشأ (نموذج CAROTAR I) لدى المستورد", "Indian importer", "Hold before import; keep 5 years from filing the Bill of Entry.", "official", CAROTAR)
add("OM-IN", "", "import", "Tariff Rate Quota (TRQ) authorisation from DGFT", "DGFT से टैरिफ दर कोटा (TRQ) प्राधिकार", "إذن حصة التعرفة (TRQ) من DGFT", "DGFT (online)",
    "In-quota rate only with TRQ authorisation and Omani certificate of origin. Annual applications for FY 2027-28 onwards close 28 February.", "official", TRQ, "trq")
add("OM-IN", "72 73 86", "import", "Steel Import Monitoring System (SIMS) registration; BIS licence where a quality order applies", "SIMS पंजीकरण; गुणवत्ता आदेश लागू हो तो BIS लाइसेंस",
    "التسجيل في نظام مراقبة واردات الصلب (SIMS)", "Ministry of Steel portal", "Register in advance (not earlier than 60 days before arrival).", "official", SIMS)
add("OM-IN", "74 76", "import", "Non-ferrous Metal Import Monitoring System (NFMIMS) registration (listed codes)", "NFMIMS पंजीकरण (सूचीबद्ध कोड)",
    "التسجيل في نظام مراقبة واردات المعادن غير الحديدية", "DGFT / Ministry of Mines portal", "For copper and aluminium codes in the annexures.", "official", NFM)
add("OM-IN", "2701", "import", "Coal Import Monitoring System (CIMS) registration", "कोयला आयात निगरानी प्रणाली (CIMS) पंजीकरण", "التسجيل في نظام مراقبة واردات الفحم",
    "Ministry of Coal portal", "", "official", CIMS)
add("OM-IN", "271311 271312", "import", "Check India's petroleum coke import conditions (end use)", "पेट्रोलियम कोक आयात शर्तें (अंतिम उपयोग) जाँचें", "تحقق من شروط استيراد فحم البترول",
    "DGFT ITC(HS) import policy", "", "confirm", ITCHS)
add("OM-IN", "7204 7404 7602", "import", "Pre-shipment inspection certificate and hazardous-waste rules for metal scrap", "धातु स्क्रैप हेतु पोत-लदान पूर्व निरीक्षण प्रमाणपत्र",
    "شهادة فحص ما قبل الشحن للخردة المعدنية", "Recognised inspection agency", "", "confirm", ITCHS)
add("OM-IN", FOOD, "import", "FSSAI food import clearance", "FSSAI खाद्य आयात मंज़ूरी", "تخليص استيراد الأغذية من FSSAI", "FSSAI", "", "confirm", "https://www.fssai.gov.in")
add("OM-IN", "06 07 08 09 10 11 12", "import", "Phytosanitary certificate and Plant Quarantine Import Release Order", "पादप-स्वच्छता प्रमाणपत्र और आयात रिलीज़ आदेश",
    "شهادة الصحة النباتية وأمر الإفراج من الحجر الزراعي", "Plant Quarantine India (PQMS)", "Plant Quarantine Order 2003; some items also need an import permit.", "official", PQ)
add("OM-IN", "01 02 03 04 05", "import", "Sanitary import permit and animal quarantine clearance", "पशु संगरोध मंज़ूरी और सैनिटरी आयात परमिट",
    "تصريح صحي للاستيراد وإفراج الحجر البيطري", "Department of Animal Husbandry and Dairying (AQCS)", "", "confirm", "https://www.dahd.gov.in")
add("OM-IN", "30", "import", "CDSCO import licence and registration for drugs", "औषधियों हेतु CDSCO आयात लाइसेंस", "ترخيص استيراد الأدوية من CDSCO", "CDSCO", "", "confirm", "https://cdsco.gov.in")


# ---------------- services (not classified by HS code; documents depend on the mode of supply) ----------------
BIZ = "https://www.business.gov.om"
add("SVC-IN-OM", "", "export", "Service contract or engagement letter stating the mode of supply", "आपूर्ति के तरीके सहित सेवा अनुबंध", "عقد الخدمة مع بيان طريقة التوريد", "Both parties", "", "confirm", "")
add("SVC-IN-OM", "", "export", "Invoice and foreign-exchange realisation records under FEMA (SOFTEX for software exports)", "फेमा के अंतर्गत बीजक और विदेशी मुद्रा प्राप्ति अभिलेख", "الفاتورة وسجلات تحصيل النقد الأجنبي", "Indian supplier; authorised dealer bank", "", "confirm", "https://www.rbi.org.in")
add("SVC-IN-OM", "", "import", "Commercial registration and activity licence in Oman (for commercial presence, mode 3)", "ओमान में वाणिज्यिक पंजीकरण और लाइसेंस (मोड 3)", "السجل التجاري وترخيص النشاط في عُمان", "MoCIIP, Oman", "", "confirm", BIZ)
add("SVC-IN-OM", "", "import", "Entry visa / work permit for staff; proof of qualification and employment (mode 4)", "कर्मचारियों हेतु वीज़ा/कार्य परमिट; योग्यता प्रमाण (मोड 4)", "تأشيرة وتصريح عمل للموظفين وإثبات المؤهلات", "Omani authorities", "", "confirm", "https://www.mol.gov.om")
add("SVC-OM-IN", "", "export", "Service contract or engagement letter stating the mode of supply", "आपूर्ति के तरीके सहित सेवा अनुबंध", "عقد الخدمة مع بيان طريقة التوريد", "Both parties", "", "confirm", "")
add("SVC-OM-IN", "", "import", "Incorporation of a company in India (mode 3, unless the sector says otherwise)", "भारत में कंपनी का निगमन (मोड 3)", "تأسيس شركة في الهند (الطريقة 3)", "Ministry of Corporate Affairs", "Horizontal commitment in Annex 8A: joint venture or wholly owned subsidiary.", "official", URL_8A)
add("SVC-OM-IN", "", "import", "FEMA / FDI reporting of foreign investment (for example Form FC-GPR)", "विदेशी निवेश की फेमा रिपोर्टिंग (FC-GPR)", "إبلاغ الاستثمار الأجنبي بموجب FEMA", "Indian company through its AD bank (RBI FIRMS)", "", "confirm", "https://www.rbi.org.in")
add("SVC-OM-IN", "", "import", "Sector licence or professional registration where the schedule requires it", "जहाँ अनुसूची में आवश्यक हो वहाँ क्षेत्र लाइसेंस/पेशेवर पंजीकरण", "ترخيص قطاعي أو تسجيل مهني حيث يشترطه الجدول", "Sector regulator in India", "", "official", URL_8A)
add("SVC-OM-IN", "", "import", "Visa for business visitors or intra-corporate transferees (mode 4)", "व्यापार आगंतुक/अंतर-कॉर्पोरेट स्थानांतरण वीज़ा", "تأشيرة لزوار الأعمال أو المنقولين داخل الشركة", "Indian immigration authorities", "Business visitors 90 days; transferees 2 years or the contract period, whichever is less.", "official", URL_8A)


def main() -> None:
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", *rows[0].keys()])
        w.writeheader()
        for i, r in enumerate(rows, 1):
            w.writerow({"id": f"D{i:02d}", **r})
    print(len(rows), "document rules written")


if __name__ == "__main__":
    main()

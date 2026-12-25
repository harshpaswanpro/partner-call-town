"""What guests complain about, and what a partner can do about it.

fix: "words"   = change the listing or a message; can start during the call
     "routine" = change how the place is run; needs a day or a week
     "money"   = needs building work or new equipment; a call alone will not fix it
"""

TOPICS = {
    "checkin": ("Check-in and keys", "words",
        r"check(ing)?[- ]?in\b[^.]{0,45}(late|slow|delay|long|wait|finish|closed|differ|difficult|confus|complicat|took|problem|issue|\bnot\b|n.t\b|queue|only|until|unclear|instruction)|(late|slow|delay|long|wait|finish|closed|differ|difficult|confus|complicat|took|problem|issue|\bnot\b|n.t\b|queue|only|until|unclear|instruction)[^.]{0,35}check(ing)?[- ]?in\b|\b(key ?card|keys?|door code|access code|entry code|key ?box|lock ?box)\b[^.]{0,35}(\bnot\b|n.t\b|work|lost|wait|problem|issue|difficult|broken|stuck|wrong)|reception (was |is )?(closed|unmanned|empty|not (open|staffed|manned))|(no one|nobody) (was )?(there|at)"),
    "find": ("Hard to find", "words",
        r"(hard|difficult|tricky|impossible|struggled?|confusing)( \w+){0,3} (find|locate) (the |our |this |it\b|property|place|hotel|reception|entrance|address|apartment|building|from|at |in the dark|as )|(hard|difficult|tricky) to (find|locate)( at first)?([.,!]|$)|wrong (address|location|pin)|no signage|no sign(s|post)? (outside|for the|on the|to the|at the|anywhere)|(couldn.t|could not|can.t) find (the )?(place|property|hotel|entrance|apartment|building)|google maps?"),
    "listing": ("Not what was listed", "words",
        r"not as (described|advertised|pictured|shown|in the (photo|picture))|mislead|false advert|(photos?|pictures?|pics|images)[^.]{0,40}(different|not|old|better|wrong|outdated|deceiv)|(different|nothing like)[^.]{0,25}(photo|picture|pics|description)|advertised|(listing|website|booking\.com|description) (said|says|stated|states|showed|shows)|not what (we|i) (booked|expected from)"),
    "charges": ("Surprise charges", "words",
        r"\b(extra|additional|hidden|unexpected|surprise)\b[^.]{0,20}\b(charges?|charged|fees?|costs?|payments?|pay)\b|\bcharged (us |me |you )?(for|extra|twice|again)|\bpay extra|\bdeposit\b|resort fee|(city|tourist) tax|cleaning fee"),
    "parking": ("Parking", "words",
        r"\b(no|not|n.t|limited|paid|pay|expensive|difficult|hard|small|tight|street|lack|cost|charge|payment|extra|only|problem|issue|find|far)\b[^.]{0,35}\bpark(ing)?\b|\bparking\b[^.]{0,45}(\bnot\b|n.t\b|difficult|hard|limited|expensive|full|small|tight|tricky|issue|problem|cost|charge|\bpay|\bpaid|\bfee|far|nightmare|challeng|extra|worst|unsafe|\$|£|€)"),
    "reply": ("Slow or no reply", "routine",
        r"\bno (reply|response|answer)|(they|host|owner|staff|hotel|property|reception|nobody|he|she) (didn.t|did not|never|would not|wouldn.t) (even )?(reply|respond|answer|get back)|never (replied|responded|answered)|(messages?|emails?|calls?)[^.]{0,20}(not (answered|returned)|unanswered|ignored)|unresponsive|(poor|bad|lack of|no) communication|(couldn.t|could not|unable to|hard to|difficult to) (contact|reach) (the |our )?(host|owner|property|hotel|staff|reception|front desk|them|him|her|any|some)"),
    "clean": ("Cleaning", "routine",
        r"\bdirty|\bdust|(not|n.t) (been )?(very |really |that |so |properly )*clean(ed)?\b|unclean|filthy|\bstain|\bmou?ldy?\b|\bhairs? (in|on|every)|\bsmell|stink|odou?r|cockroach|bed ?bugs?|sticky|grubby|grimy"),
    "noise": ("Noise", "routine", r"nois[ey]|\bloud|sound ?proof|thin walls?|hear (every|the|people|our|other|all)"),
    "breakfast": ("Breakfast", "routine",
        r"breakfast[^.]{0,60}(\bnot\b|n.t\b|poor|basic|limited|cold|bad|better|expensive|disappoint|same|average|more|little|less|lack|no |only|improve|crowded|variety|choice|upgrade)|(\bno\b|poor|limited|disappoint|expensive|basic|cold|bad|lack|average|only|\bnot\b|n.t\b)[^.]{0,30}breakfast"),
    "staff": ("Staff and service", "routine",
        r"\brude|unfriendly|unhelpful|unprofessional|impolite|(not|n.t) (very |so |really |the |that |overly )*(helpful|friendl|welcoming|attentive|knowledgeable)|(poor|bad|slow|terrible) (customer )?service|staff (was|were|is|are|seemed?) (not|poor|slow|lack|bad)"),
    "wifi": ("Wi-Fi", "routine",
        r"\bwi-? ?fi\b|\binternet\b"),
    "water": ("Shower and hot water", "money",
        r"\b(no|not|n.t|without|lack of|lukewarm|enough|little|only|limited)\b[^.]{0,30}hot water|hot water[^.]{0,30}(\bnot\b|n.t\b|ran|issue|problem|only|slow|long|run)|water pressure|cold (water|shower)|shower[^.]{0,25}(\bnot work|weak|cold|broken|leak|poor|pressure|flood|n.t work|dribbl|trickl)|\bleak|\bdrain"),
    "climate": ("Heating and cooling", "money",
        r"(\bno|\bnot|n.t\b|broken|noisy|loud|poor|without|old|weak|only)[^.]{0,30}(air[- ]?con|aircon|\ba/?c\b|heating|heater)|(air[- ]?con|aircon|\ba/?c\b|heating|heater)[^.]{0,30}(\bnot\b|n.t\b|broken|nois|loud|poor|weak|old|off|limited)|room[^.]{0,20}(too|very|so|really|freezing|quite) (hot|cold|warm)\b|freezing|stuffy|ventilat"),
    "bed": ("Beds and pillows", "money",
        r"\bbeds?\b[^.]{0,30}(\bhard|uncomfort|\bsmall|soft|\bold|not (very |so |that |too )?comf|squeak|creak|spring)|\bmattress|\bpillows?\b|uncomfortable bed"),
    "small": ("Small rooms", "money", r"(room|bathroom|space|apartment|shower)s?[^.]{0,20}\b(small|tiny|cramped|tight)|(small|tiny|cramped) (room|bathroom|space|shower)"),
    "dated": ("Old or broken", "money",
        r"\b(out)?dated\b|run[- ]?down|(need|require|due|could)[^.]{0,25}(renovat|refurb|updat|repair|maintenance|refresh|paint)|\bworn|(look|bit|little|room|hotel|decor|showing)[^.]{0,15}\btired(ness)?\b|\bbroken|old[- ]fashioned|shabby"),
    "stairs": ("Stairs and lifts", "money", r"\bstairs?\b|no (lift|elevator)|steps\b|(lift|elevator)[^.]{0,25}(not|broken|slow|small|out)"),
}
FIXES = ("words", "routine", "money")
CALL = [k for k, v in TOPICS.items() if v[1] != "money"]

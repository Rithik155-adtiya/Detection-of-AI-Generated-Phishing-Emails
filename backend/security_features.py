"""Bounded English patterns. Findings describe observations, never authentication."""
import re
from urllib.parse import urlsplit
from dataclasses import dataclass

PRESSURE = {
    "Urgency": (r"urgent(?:ly)?|immediately|right away|asap|today|deadline|now|expires? soon|within \d+ hours?", "A deadline may shorten the time available to check the request."),
    "Fear": (r"unfamiliar|compromised|unauthori[sz]ed|suspicious activity|breach|fraud", "A possible security problem is mentioned."),
    "Threat": (r"los[et] access|lock(?:ed)?|suspend(?:ed)?|suspension|blocked?|terminat(?:e|ion)|deactivat(?:e|ion)", "The message suggests a loss of service or access."),
    "Repeated pressure": (r"final warning|last chance|no exceptions|without delay|last call|act now", "The wording discourages delay."),
    "Authority": (r"director|manager|management|ceo|administrator|principal|dean|head office|support|payroll", "A position of trust is invoked. Its identity is unverified."),
    "Secrecy": (r"keep (?:this|it) (?:secret|private|confidential)|privately|between us|do not tell|don't tell|in confidence", "Private handling is requested, which can prevent independent checks."),
    "Incentive": (r"prize|bonus|reward|award|winner|bursary|refund|claim|cashback", "A potential benefit may encourage action."),
}
OBJECTS = {
    "Password": r"passwords?|passphrase|login details|credentials?",
    "OTP": r"otps?|one[ -]?time (?:passwords?|codes?|passcodes?)|(?:security|login|verification|authentication|sms) codes?|passcodes?|2fa codes?",
    "PIN": r"pins?",
    "Banking details": r"(?:bank(?:ing)?|card|account) (?:details|number|information)|bank account(?: number)?|cvv|routing number|iban",
    "Identity data": r"(?:national |government )?id(?: card)?|passport(?: scan)?|personal (?:details|information)|date of birth|social security number",
    "Recovery code": r"(?:account )?(?:recovery|backup|reset) codes?",
}
ASK = r"share|send|submit|tell|forward|give|e-?mail|text|message|reply(?:ing)? with|provide|disclose|enter|confirm|supply|attach|pass along|upload|type|verify|need|drop|reveal|return"
PROTECT = r"never|do not|don't|dont|won't|will not|not to|avoid|without|beware|ignore|report (?:any|such|this)|watch (?:out )?for|keep .{0,35}(?:private|yourself|secret)|scam|phishing example|fraudulent|no need to|not sharing|refrain from|should not|shouldn\x27t"
MONEY = r"(?:wire|transfer|pay|send|make|buy|purchase|remit)\b.{0,55}\b(?:money|balance|funds|gift cards?|fee|payment|account|deposit|cash|amount)|(?:pay|transfer|wire) (?:rs\.? ?|[$₹])?\d+|(?:payment|fee) is required"
ACCESS = r"(?:authori[sz]e|accept|approve|allow|grant|give)\b.{0,55}\b(?:access|login|sign[ -]?in|prompt|authentication)|let me into|install remote"
VERIFY = r"(?:verify|validate|confirm|update)\b.{0,30}\b(?:identity|account|profile|login)\b.{0,45}\b(?:link|here|below|click|form)|(?:click|follow|visit|use)\b.{0,45}\b(?:verify|validate|confirm|log in|sign in)"
ACTIONS = {
    "Sensitive request":"Request for confidential information",
    "Money request":"Request for financial action",
    "Identity request":"Request for identity verification",
    "Access request":"Request for account access",
    "Protective guidance":"Security awareness",
    "Account guidance":"Legitimate account guidance",
    "Event":"Meeting or event reminder",
    "Notice":"Informational notification",
}
NOTES = {
    "Sensitive request":"A disclosure verb is linked to private information.",
    "Money request":"The sender asks for a transfer, payment or purchase.",
    "Identity request":"The sender asks for identity data or directs verification through a link.",
    "Access request":"The sender requests access or approval of a sign-in.",
    "Protective guidance":"The wording discourages disclosure or frames a request as a warning.",
    "Account guidance":"The message refers to account management or independent support.",
    "Event":"The message refers to a scheduled event.",
    "Notice":"The message contains notification or reminder language.",
}


@dataclass(frozen=True)
class Finding:
    name: str
    reason: str
    quote: str = ""
    tone: str = "neutral"


def match(pattern,text):
    return re.search(r"\b(?:"+pattern+r")\b",text,re.I)


def domain(value):
    try:
        host = urlsplit(value if "://" in value else "//"+value).hostname
        if host and "." in host and not re.search(r"\s",host):
            return host.lower().rstrip(".")
    except ValueError:
        pass
    return ""


def metadata(mail):
    found = []
    addresses = []
    for label,address in [("Sender",mail.sender),("Reply-To",mail.reply_to)]:
        if address and not re.fullmatch(r"[^@\s<>]+@[\w.-]+\.[\w-]+",address):
            found.append(Finding("Malformed "+label,"Address syntax is incomplete.",address,"link"))
        elif not address and label == "Sender":
            found.append(Finding("Missing sender","Sender consistency cannot be checked."))
        addresses.append(address.rsplit("@",1)[-1].lower() if "@" in address else "")
    if all(addresses) and mail.sender.lower()!=mail.reply_to.lower():
        found.append(Finding("Reply-To mismatch","Replies go to a different "+("domain." if addresses[0]!=addresses[1] else "mailbox."),mail.reply_to,"link"))
    urls = re.findall(r"https?://[^\s<>\"']+",mail.text,re.I)
    for caption,target in mail.links:
        shown,actual = domain(caption),domain(target)
        if shown and actual and shown!=actual:
            found.append(Finding("Link mismatch","Displayed host differs from the HTML destination.",caption+" → "+target,"link"))
        if actual:
            urls.append(target)
        elif target:
            found.append(Finding("Unverified destination","No comparable destination host.",caption,"link"))
    for url in urls:
        host = domain(url)
        if host and addresses[0] and host!=addresses[0]:
            found.append(Finding("Different link host","Exact host differs from the sender domain. Third-party services can be legitimate.",url,"link"))
            break
    return found, bool(urls)


def inspect_mail(mail):
    text = mail.normalized
    found, has_link = metadata(mail)
    seen = {item.name for item in found}

    def add(name, reason, quote, tone="neutral"):
        if name not in seen:
            found.append(Finding(name,reason,quote,tone))
            seen.add(name)

    for name,(pattern,reason) in PRESSURE.items():
        hit = match(pattern,text)
        if hit:
            add(name,reason,hit.group(),"pressure")
    # A contrast or a new sentence can introduce a separate, unprotected demand.
    # Do not attribute quoted demands to the author of a warning.
    quotation = re.compile(r"""[“"']([^“”"'\n]{1,220})[”"']""")
    warning = r"warning|example|scam|beware|phishing|avoid|ignore|report|fraud|suspicious|fake|do not trust"
    for clause in re.split(r"[.!?;\n]+|\b(?:but|however|instead|then)\b|,\s*(?=(?:please )?(?:send|share|give|reply|provide)\b)",text,flags=re.I):
        clause = clause.strip()
        if not clause:
            continue
        objects = [name for name,pattern in OBJECTS.items() if match(pattern,clause)]
        for name in objects:
            add(name,"This information is mentioned. A mention alone does not imply disclosure.",clause)
        if quotation.search(clause) and match(warning,quotation.sub(" ",clause)):
            add("Protective guidance",NOTES["Protective guidance"],clause,"safe")
            clause=quotation.sub(" ",clause)
            objects=[name for name,pattern in OBJECTS.items() if match(pattern,clause)]
        guarded = match(PROTECT,clause)
        ask = match(ASK,clause)
        if guarded and (not ask or guarded.start() <= ask.start() or match("keep|avoid",clause)):
            if objects or match(r"share|send|reply|access|request|click|code|scam|phishing",clause):
                add("Protective guidance",NOTES["Protective guidance"],clause,"safe")
            continue
        if objects and ask and not match(r"in person|official app|your usual|own device",clause):
            key = "Identity request" if "Identity data" in objects else "Sensitive request"
            add(key,NOTES[key],clause,"risk")
        for key,pattern in [("Money request",MONEY),("Access request",ACCESS),("Identity request",VERIFY)]:
            if match(pattern,clause):
                add(key,NOTES[key],clause,"risk")
        for key,pattern in [("Account guidance",r"reset|settings|help desk|official|usual app|support|sign[ -]?in"),
                            ("Event",r"meeting|event|invitation|workshop|interview|call|agenda|session|conference"),
                            ("Notice",r"reminder|notification|notice|announc\w+|exam\w*|deadline|update|ready|available|confirmed|shipped|timetable|schedule|moved|starts?|posted|due|check|review")]:
            if match(pattern,clause):
                add(key,NOTES[key],clause)
    intent = next((v for k,v in ACTIONS.items() if k in seen),"Unclear action")
    features = {k:1.0 for k in seen}
    features["Any sensitive action"] = float(any(f.tone=="risk" for f in found))
    features["Link present"] = float(has_link)
    return intent, found, features

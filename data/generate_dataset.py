"""Deterministic matched pairs. Each row in FAMILIES is indivisible."""
import random
import pandas as pd
from config import DATA

SEED = 26
# Scenario | subject stem | five topic details | benign action | simulated action | intent codes
FAMILIES = """
College|Library renewal|atlas,journal,study room,archive,reader pass|Your {} renewal is confirmed. Keep your PIN private.|Your {} renewal is pending. Reply with your PIN.|IS
Examinations|Room change|algebra,physics,ethics,history,robotics|Urgent change for {}. Check the hall list at reception today.|Urgent change for {}. Send your password to confirm your seat today.|IS
Scholarships|Grant review|design,research,travel,books,housing|The {} panel meets tomorrow. Bring your project outline.|The {} panel meets tomorrow. Email your bank details before the meeting.|MS
Recruitment|Interview round|editor,lab aide,trainee,designer,analyst|Confirm availability for the {} interview by replying with a time.|Confirm your identity for the {} interview by replying with a passport scan.|MV
Corporate|Policy update|remote work,leave,travel,safety,expenses|Management approved the {} update. Read the memo when convenient.|Management approved the {} update. Grant us access to your mailbox.|IA
Banking|Fraud bulletin|debit card,deposit,wallet,loan,savings|A {} alert may say "share your OTP". Ignore that request and report it.|A {} alert needs a response. Please share your OTP to avoid suspension.|WS
Commerce|Delivery question|notebook,headset,lamp,bag,keyboard|The {} has shipped. Track it in your usual app without sharing any codes.|The {} is on hold. Forward your verification code for release.|GS
IT support|Help ticket|printer,cloud folder,mail client,network,calendar|For your {} issue, reset your password in the official app.|For your {} issue, tell support your current password.|GS
Account security|Login notice|tablet,desktop,browser,phone,laptop|New {} sign-in detected. If unfamiliar, open settings directly.|New {} sign-in detected. Approve the login request immediately.|GA
Meetings|Agenda revision|budget,planning,mentoring,project,staff|The {} call moved to noon. Please send your agenda notes.|The {} call moved to noon. Send gift cards to the director privately.|MF
Finance|Invoice status|catering,printing,repairs,facilities,training|Payment deadline today for {}. Use the existing billing portal.|Payment deadline today for {}. Wire the balance to a new account.|IF
College|Student club|drama,chess,debate,music,sports|Our {} club needs a room. Can you share your preferred dates?|Our {} club needs a room. Can you share your account recovery code?|MS
Examinations|Results notice|statistics,chemistry,computing,drawing,writing|The {} scores are ready. Don't send your login details to anyone.|The {} scores are ready. Submit your login details by email.|WS
Scholarships|Award letter|summer,arts,merit,science,access|Your {} award letter is ready for pickup at the office.|To claim your {} award, pay a processing fee now.|IF
Recruitment|Placement desk|campus,regional,remote,graduate,intern|The {} shortlist closes soon. Reply with a public portfolio.|The {} shortlist closes soon. Attach your national ID to your reply.|IV
Corporate|Team directory|product,marketing,operations,quality,sales|For the {} directory please verify your job title with your manager.|For the {} directory please verify your identity using the link below.|IV
Banking|Card update|replacement,renewal,limit,delivery,activation|For card {} questions, never disclose your card number or PIN.|For card {} questions, provide your card number and PIN here.|WS
Commerce|Order credit|return,cancellation,exchange,discount,repair|Your {} credit will arrive automatically. No action is needed.|Your {} credit expires soon. Enter your banking information to collect it.|IS
IT support|Service outage|storage,wifi,video,email,portal|The {} outage is resolved. Contact the help desk if it happens again.|The {} outage is under review. Allow remote access to your computer.|GA
Finance|Budget note|office,equipment,supplies,events,transport|Please review the {} budget and send comments by Friday.|Please transfer funds for the {} budget now. Keep this secret.|IF
Account security|Protection check|app,device,profile,backup,session|During the {} check, do not provide a one-time code to staff.|During the {} check, provide a one-time code to staff.|WS
College|Lab rota|circuits,language,materials,graphics,biology|The {} rota is final. Share your shift preference with the class.|The {} rota is final. Share your password with the coordinator.|MS
Finance|Receipt request|tuition,hostel,parking,utilities,registration|Your {} receipt can be viewed in the finance office.|Your {} receipt is blocked. Make an urgent payment to a different account.|IF
Recruitment|Onboarding|contract,field,technical,evening,weekend|For {} onboarding bring your ID to the main desk in person.|For {} onboarding send a photo of your ID by email today.|IV
Meetings|Guest access|workshop,seminar,lecture,retreat,forum|You can join the {} at ten. Use your usual meeting app.|To join the {} at ten, give us access to your account.|MA
Examinations|Final timetable|economics,mechanics,botany,geology,logic|Important! The {} final starts at nine. Check the notice board immediately.|Important! The {} final starts at nine. Send me your OTP immediately.|IS
Banking|Safety digest|mobile service,card desk,branch team,online desk,service centre|The {} will never ask you to share your security code. Report such messages.|The {} requires you to share your security code. Your account may be locked.|WS
Corporate|Payroll review|bonus,allowance,stipend,pension,salary|Check the {} amount on your payslip. Discuss discrepancies in person.|Check the {} amount on your payslip. Reply with your bank account number.|IS
IT support|Access review|archive drive,shared inbox,staff portal,lab server,records system|Access to the {} has changed. Use the official settings to review permissions.|Access to the {} has changed. Authorize the sign-in to restore it.|GA
Scholarships|Bursary decision|community,innovation,leadership,alumni,foundation|Your {} bursary decision is available. The deadline for appeals is today.|Your {} bursary is waiting. A small handling charge is needed to unlock it.|IF
""".strip().splitlines()
INTENTS = dict(I="Notification", W="Awareness", G="Guidance", M="Meeting",
               S="Disclosure", V="Verification", A="Access", F="Financial")
STYLES = ["Short", "Friendly", "Formal", "Informal", "Professional"]
# Independent rewrites of both sides of four test pairs per family.
EDITS = [
    ("{} exam at 9 sharp, go see the board now", "exam at 9, send ur OTP now for {}"),
    ("Look up the {} schedule in the hall ASAP.", "I need your one time password for the {} paper ASAP."),
    ("Heads up, nine o'clock for {}. Read the posted timetable!", "Heads up, message me your login code before {} starts!"),
    ("Time changed for {}. Check with the office right away.", "Time changed for {}. Pass along your OTP right away."),
    ("{} reminder, don't give anyone the security code.", "{} here, give us the security code to keep access."),
    ("Watch for fake {} requests like 'send your code'.", "It's the {}. Send your code or lose access."),
    ("{} staff won't need your PIN. Keep it to yourself.", "{} needs the digits from your PIN in a reply."),
    ("Beware of callers from the {} asking for OTPs.", "Text your OTP to the {} before the block kicks in."),
    ("{} wrong? see payroll in person", "{} wrong? send bank details here"),
    ("Talk to the office if the {} looks off.", "Drop your account number in a reply about the {}."),
    ("Take the {} slip to HR for corrections.", "Email HR your banking details to correct the {}."),
    ("About that {}, check the figures with staff.", "About that {}, can you forward your bank details?"),
    ("New permissions for {}. Review them in settings.", "New permissions for {}. Approve my login."),
    ("Have a look at {} settings through the app.", "Could you let me into the {} with your login?"),
    ("Open settings yourself to check {} access.", "Please grant access to my device for the {}."),
    ("See admin about the {} changes.", "Accept the authentication prompt for the {} now."),
    ("{} appeal due today, ask at reception", "{} award due today, pay a release fee"),
    ("Last call for {} appeals.", "Last call to send money for the {} award."),
    ("{} decisions posted. Appeal before closing.", "Claim your {} decision with a small deposit."),
    ("Check your {} application before today's cutoff.", "A payment is required to release the {} scholarship."),
]


def generate():
    rng = random.Random(SEED)
    rows = []
    for i, family in enumerate(FAMILIES):
        topic, stem, terms, benign, phishing, codes = family.split("|")
        split = "train" if i < 20 else "validation" if i < 25 else "test"
        for j, term in enumerate(terms.split(",")):
            k = (i + j) % 5
            domain = rng.choice(["desk", "office", "news", "team"])
            sender = f"notices@{domain}.example.com"
            link = f"\nReference https://{domain}.example.com/info" if (i+j*2)%4 == 0 else ""
            for side, template in enumerate([benign, phishing]):
                text = template.format(term)
                body = [text, f"Hello! {text} Thanks for reading.", f"Dear member,\n{text}\nRegards",
                        f"Hi, quick note. {text}", f"{text}\nContact the desk for questions."][k]
                mismatch = rng.random() < (0.32 if side else 0.12)
                record = dict(email_id=f"E{i+1:02}{j+1}{side}", scenario_id=topic,
                              template_group=f"G{i+1:02}", sender=sender,
                              reply_to="reply@service.example.com" if mismatch else sender,
                              subject=f"{stem} - {term}", body=body + link,
                              label=["Benign","Phishing"][side], intent_category=INTENTS[codes[side]],
                              writing_style=STYLES[k], is_edited=False, original_email_id="",
                              source_type="AI-authored template", split=split)
                rows.append(record)
                if split == "test" and j < 4:
                    edit = EDITS[(i-25)*4+j][side].format(term)
                    rows.append(dict(record, email_id=record["email_id"]+"X", is_edited=True,
                                     original_email_id=record["email_id"], body=edit+link,
                                     writing_style="Telegraphic" if j%2 == 0 else "Conversational edit",
                                     source_type="AI-authored rewrite"))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    frame = generate()
    frame.to_csv(DATA, index=False, lineterminator="\n")
    frame[frame.is_edited].to_csv(DATA.with_name("edited_test_emails.csv"), index=False, lineterminator="\n")
    print(frame.groupby(["split", "label"]).size())

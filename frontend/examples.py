from backend.preprocessing import Mail

EXAMPLES = [
    Mail("Hi everyone,\n\nThe robotics club meeting has moved to Room 12 at 3 PM on Thursday. Please bring your project notes.\n\nClub Office",
         "Thursday meeting update","club@campus.example.com","club@campus.example.com"),
    Mail("Your student account may be suspended. Reply with your password and OTP immediately.",
         "Student account review","office@campus.example.com","reply@desk.example.com"),
    Mail("Never share your OTP or password. A message that says “send your OTP” is a warning sign. Report such messages to the help desk.",
         "Account safety reminder","safety@campus.example.com",""),
]

PAIRS = {
    "Same meaning, different style":("Please send your password by email today.","Hi, could you email me your password when you have a moment?",("Phishing","Phishing")),
    "Similar words, different action":("Never share your OTP.","Please share your OTP.",("Benign","Phishing")),
    "Live editing exercise":("The workshop moves to Monday. Please bring your notes.","Quick update, our workshop is Monday. Bring notes!",("Benign","Benign")),
    "Security warnings":("Never share your password with support.","Avoid messages asking you to send a password. Report the request.",("Benign","Benign")),
    "Urgent college notices":("Urgent! The chemistry exam starts at 9. Check the notice board.","Exam moved to 9 AM. Please check your room immediately.",("Benign","Benign")),
}

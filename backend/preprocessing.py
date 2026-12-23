"""Parse in memory. No remote resources, HTML rendering, or attachment handling."""
from dataclasses import dataclass
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from html.parser import HTMLParser
from pathlib import Path
import re
import unicodedata
from config import MAX_TEXT, MAX_UPLOAD


@dataclass(frozen=True)
class Mail:
    body: str
    subject: str = ""
    sender: str = ""
    reply_to: str = ""
    links: tuple = ()

    def validate(self):
        for value, limit in [(self.body,MAX_TEXT),(self.subject,300),(self.sender,320),(self.reply_to,320)]:
            if not isinstance(value,str) or len(value)>limit or "\x00" in value:
                raise ValueError("Invalid text or size. Use up to 20,000 body characters, 300 for subject and 320 per address.")
        if not self.body.strip():
            raise ValueError("Enter an email body or upload a readable message.")
        if any(re.search(r"[\r\n]",s) for s in (self.subject,self.sender,self.reply_to)):
            raise ValueError("Each email header must fit on one line.")
        return self

    @property
    def text(self):
        return (self.subject.strip()+"\n"+self.body.strip()).strip()

    @property
    def normalized(self):
        return unicodedata.normalize("NFKC",self.text).replace("’","'").replace("\u200b","")


class Extractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.links = [], []
        self.hidden = 0
        self.anchor = None

    def handle_starttag(self,tag,attrs):
        if tag in ("script","style","head","template"):
            self.hidden += 1
        if self.hidden:
            return
        if tag in ("p","div","br","li","tr"):
            self.parts.append("\n")
        if tag == "a":
            self.anchor = (dict(attrs).get("href") or "",len(self.parts))

    def handle_data(self,data):
        if not self.hidden:
            self.parts.append(data)

    def handle_endtag(self,tag):
        if tag in ("script","style","head","template"):
            self.hidden = max(0,self.hidden-1)
        if tag == "a" and self.anchor:
            href,index = self.anchor
            self.links.append(("".join(self.parts[index:]).strip(),href))
            self.anchor = None


def from_html(html):
    parser = Extractor()
    parser.feed(html)
    parser.close()
    parser.handle_endtag("a")
    return "".join(parser.parts).strip(), tuple(parser.links)


def parse_upload(name,raw):
    ext = Path(name).suffix.lower()
    if ext not in (".eml",".txt") or not 0 < len(raw) <= MAX_UPLOAD or b"\0" in raw:
        raise ValueError("Choose a nonempty .txt or .eml file up to 256 KiB, without binary content.")
    try:
        if ext == ".txt":
            decoded = raw.decode("utf-8-sig")
            if any(ord(c)<32 and c not in "\n\r\t" for c in decoded):
                raise ValueError()
            mail = Mail(decoded)
        else:
            msg = BytesParser(policy=policy.default).parsebytes(raw)
            if msg.defects or not any(msg.get(k) for k in ("From","Subject","To","Date")):
                raise ValueError()
            part = msg.get_body(preferencelist=("html","plain"))
            if not part or part.get_filename() or part.is_attachment():
                raise ValueError()
            body,links = (from_html(part.get_content()) if part.get_content_type()=="text/html"
                          else (part.get_content(),()))
            def address(k):
                value = str(msg.get(k,""))
                return parseaddr(value)[1] or value
            mail = Mail(body,str(msg.get("Subject","")),address("From"),address("Reply-To"),links)
    except Exception:
        raise ValueError("Unable to read this message. Use UTF-8 text or a valid EML with a text body.") from None
    return mail.validate()

"""Step 1 of the cascade: rules for the clear cases.

A price with a phone number is NOT a scam: honest shops write that every day. The scam rules need a request:
send money for a strange reason, or give a secret code or card number.
There is no rule for insults: the same word can be a joke or an insult, so the model decides.
"""
import re

from app.text import normalise

SEND = (r"(?:\b(?:(?:r?envoy|pay|vers|r[eé]gl|r[eé]gularis)e[zr]|envoie|paie|[aà] verser|vire[zr]"
        r"|transf[eé]re[zr]|recharge[zr]|[aei]?b3a?th\w*|[k5]h?all?e?s\w*|7aw+[ei]l\w*|sob+)\b"
        r"|ابعث|ابعت|تبعث|خلص|تخلص|حول|تحول|ادفع|صب )")
GIVE = (r"(?:\b(?:r?envoye[zr]|envoie|transmett(?:ez|re)|indique[zr]|besoin|donne[zr]?"
        r"|communique[zr]|confirme[zr]|entre[zr]|saisisse[zr]|[aei]?b3a?th\w*|a?3tin[aei]\w*|a?3tini)\b|ابعث"
        r"|ابعت|تبعث|اعطينا|اعطيني|عطيني|اكتب)")
MONEY = (r"(?:\d+\s*(?:dt|dinars?|d|tnd|€|euros?)\b|\d+\s*(?:دينار|دنانير|دت|د\b)"
         r"|\b(?:flous|argent|mandat|virement|d17)\b|فلوس|حواله|منداط|مندا)")
SECRET = (r"(?:\bmot de passe\b|\bcode (?:secret|re[cç]u|sms|de confirmation|de v[eé]rification|de la carte)\b"
          r"|\bnum[eé]ro de (?:votre |la |ta )?carte\b|\bcarte bancaire\b|\bdate d'expiration\b|\brib\b|\bcvv\b"
          r"|\bcarte d'identit[eé]\b"
          r"|\b(?:el |l )?code (?:elli|eli|li|ili)\b|\bnoumrou (?:el |l )?(?:carta|carte)\b|\bmot de pass\b"
          r"|كلمه السر|الكود (?:اللي|الي)|كود السر|الرقم السري|نومرو الكارطه|رقم البطاقه|بطاقه التعريف)")
# Reasons that a scammer gives before asking for money
PRETEXT = (r"(?:\bgagn[eé]|\bheureux gagnant|\br[ae]?b[ae]?[7h]t|\bjeyza|\bjayza|ربحت|جايزه|جائزه"
           r"|\bbloqu[eé]|\bsuspendu|\bcoup[eé]e|\bdouane|(?<!sans )\bfrais (?:de |d'|dossier)|مصاريف|مصروف"
           r"|\bpar erreur|\bbel? 8?gh?alta|بالغلط|\bmsakk?er|\bm7a[jg]+[ei]?z|محجوز|مسكر|معلق|ديوانه"
           r"|\bavance\b|\bacompte|\b3arboun|عربون|\bavant (?:de voir|la visite)|\b9bal ma|قبل ما)")
TRANSFER = r"(?:\bmandat\b|\bvirement\b|\bd17\b|\brecharge\b|حواله|مندا)"
PHONE = r"(?<!\d)(?:\+?216[\s.]?)?\d{2}[\s.]?\d{3}[\s.]?\d{3}(?!\d)"

FOLLOW = (r"(?:\b(?:abonne[zr]?|aime[zr] (?:la|ma|notre) page|like[zr]?|follow\w*|partage[zr]|tague[zr]|suive[zr]"
          r"|jaime|j'aime|partagi\w*|abonni\w*)\b|\bpage (?:mte3i|mta3i|mte3na|mta3na)\b"
          r"|\b(?:lien|link)\b.{0,20}\b(?:bio|profil\w*)\b|ابوني|لايك|بارطاجي|برطاج|الرابط في البروفيل)")
CLEAR_OFFER = r"(?:\d+\s*(?:dt|dinars?|d|tnd|%)(?!\w)|%\s*\d+|\d+\s*(?:دينار|دنانير|دت))"

SHORT_LINK = r"\b(?:bit\.ly|tinyurl\.com|t\.co|cutt\.ly|is\.gd|goo\.gl|rb\.gy)/|https?://\d+\.\d+\.\d+\.\d+"


# Asking to follow one's own page or account
MY_PAGE = (r"\b(?:abonne[zr]?|suive[zr]|suivant|follow|like[zr]?)\b.{0,30}\b(?:page|compte|cha[iî]ne|chaine)\b"
           r"|(?:تابع|متابعه|اشترك|اشتراك|follow).{0,30}(?:صفح|قنا|حساب)|(?:قنا|صفح).{0,20}(?:اشتراك|متابعه)")


def near(first, second, text, distance=40):
    """Is `second` written at most `distance` characters after `first`?"""
    return re.search(first + ".{0," + str(distance) + "}?" + second, text) is not None


def check_rules(text):
    """Return (label, reason) when a rule is sure, otherwise None."""
    text = normalise(text)
    if near(GIVE, SECRET, text):
        return "scam", "asks for a secret code, a card number or an identity document"
    if near(SEND, MONEY, text) and re.search(PRETEXT, text):
        return "scam", "asks to send money because of a prize, a blocked item, a fee or an advance"
    if near(SEND, TRANSFER, text) and re.search(PHONE, text):
        return "scam", "asks for a money transfer and gives a phone number"
    asks_followers = len(re.findall(FOLLOW, text)) >= 2 or re.search(MY_PAGE, text)
    if asks_followers and not re.search(CLEAR_OFFER, text):
        return "spam", "asks for followers, likes or shares without a clear offer"
    return None


def has_suspicious_link(text):
    """Short links and links to a bare IP address hide where they go: a human must look."""
    return re.search(SHORT_LINK, text.lower()) is not None

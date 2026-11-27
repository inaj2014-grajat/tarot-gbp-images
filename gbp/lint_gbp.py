#!/usr/bin/env python3
import argparse, json, re, sys, pathlib

ERR_PATTERNS = [
    (r"(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}\b", "phone number (Google rejects posts with phone numbers)"),
    (r"\b\d{3}[\s.-]\d{3}[\s.-]\d{4}\b", "phone number pattern"),
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "email address (Google may remove posts with contact info)"),
    (r"(?<![\w.])@[A-Za-z0-9_.]{3,}", "social handle (Google may remove posts with contact info)"),
    (r"https?://|www\.|wa\.me", "link in body (put links in the CTA button only)"),
    (r"#\w+", "hashtag (not used on Google Business Profile)"),
    (r"\b(guarantee[sd]?|100\s?%|definitely will|will surely|pakka|confirm(ed)? result|cure[sd]?|miracle)\b",
     "guarantee/claim language (brand rule: guidance, never certainty)"),
    (r"\b(you will (get|marry|meet|receive|find|lose|win)|will happen|is coming (to|into) your life)\b",
     "definitive prediction (brand rule: frame as guidance and reflection)"),
    (r"\b(black magic|vashikaran|curse removal|evil eye removal)\b", "restricted/spammy service claim"),
    (r"\b(diagnos\w*|medical|legal advice|investment advice)\b", "health/legal/financial advice wording"),
]
WARN_PATTERNS = [
    (r"\b(she|her)\b", "third-person she/her — brand voice is second-person 'you'"),
    (r"\bPOV\b", "POV hook"),
    (r"\b(DM|link in bio|comment below)\b", "Instagram-only CTA"),
]
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF]")

def lint(text, image=None, cta_url=None, image_text=""):
    text = text.strip(); errors, warnings = [], []; n = len(text)
    if n > 1500: errors.append(f"too long: {n} chars (max 1500)")
    if n < 250: warnings.append(f"short: {n}")
    elif n > 900: warnings.append(f"long: {n}")
    for scope, s in (("text", text), ("image text", image_text)):
        for pat, msg in ERR_PATTERNS:
            m = re.search(pat, s, re.I)
            if m: errors.append(f"{scope}: {msg} -> '{m.group(0)}'")
    for pat, msg in WARN_PATTERNS:
        m = re.search(pat, text, re.I if "DM" not in pat else 0)
        if m: warnings.append(f"{msg} -> '{m.group(0)}'")
    if len(EMOJI.findall(text)) > 2: errors.append("more than 2 emoji")
    caps = [c for c in re.findall(r"\b[A-Z]{4,}\b", text) if c not in {"TAROT", "CHARU"}]
    if len(caps) > 2: errors.append(f"shouty caps: {caps[:5]}")
    if not re.search(r"\byou(r|rs|rself)?\b", text, re.I): warnings.append("no 'you'")
    if cta_url is not None and not re.match(r"^https://", cta_url): errors.append("CTA URL must start with https://")
    if image:
        p = pathlib.Path(image)
        if not p.exists(): errors.append("image missing")
        else:
            if p.stat().st_size > 5*1024*1024: errors.append("image > 5 MB")
            from PIL import Image
            w, h = Image.open(p).size
            if w < 400 or h < 300: errors.append(f"image {w}x{h} below 400x300")
    return {"pass": not errors, "chars": n, "errors": errors, "warnings": warnings}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True); ap.add_argument("--image"); ap.add_argument("--cta-url"); ap.add_argument("--image-text", default="")
    a = ap.parse_args()
    r = lint(pathlib.Path(a.text).read_text(encoding="utf-8"), a.image, a.cta_url, a.image_text)
    print(json.dumps(r, indent=2, ensure_ascii=False)); sys.exit(0 if r["pass"] else 1)

#!/usr/bin/env python3
"""The pages a new website needs: About, Speakers and credits, Takedown and contact, Privacy.
Used by build_sources_graph.py (it calls build()).  Edit the words in .work/site_pages/*.html (they are made the first time
with a plain-language draft); the Speakers page is made from the data every time.

Placeholders in the text files:  {{CHANNEL}}  {{CHANNEL_URL}}  {{CONTACT}}  {{N_REELS}}  {{N_TALKS}}  {{COUNTER_NOTE}}
"""
import html, os, re

H = html.escape
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(ROOT, ".work", "site_pages")

DEFAULTS = {
"about.html": """<h1>About these reels</h1>
<p>{{CHANNEL}} shares short reels cut from long Kannada devotional talks of the Madhwa tradition. Most of these talks run an
hour or more. A reel of under a minute holds one clear teaching and points you back to the full talk and to the speaker.</p>
<h2>How the reels are made</h2>
<ul>
<li>A person chooses the talk. A moment is picked only if it makes sense on its own and ends on a complete thought.</li>
<li>The speaker is named in every reel and every description, with a link to the full talk.</li>
<li>The subtitles give the meaning of what was said. Nothing is added, and a Sanskrit verse or a name is never guessed.</li>
<li>Passages that attack other traditions, communities or people are left out.</li>
</ul>
<h2>Whose talks are these?</h2>
<p>The talks belong to their speakers and to the institutions that recorded and published them. {{CHANNEL}} does not claim any
copyright over them. The videos stay on YouTube and are shown here through YouTube's own player. See
<a href="speakers.html">Speakers and credits</a> for who spoke, where each talk comes from, and the link to every full talk.</p>
<h2>Where to watch</h2>
<p>You can watch {{N_REELS}} reels from {{N_TALKS}} talks on the <a href="library.html">reels page</a>, or on the
<a href="{{CHANNEL_URL}}">{{CHANNEL}} YouTube channel</a>. The reels page has a larger-text button, a high-contrast view and
Kannada descriptions.</p>
<p class="mute">To ask a question, or to ask for a reel to be removed, see <a href="contact.html">Takedown and contact</a>.</p>""",

"contact.html": """<h1>Takedown and contact</h1>
<div class="card" id="reelnote" hidden><h3>About this reel</h3><p id="reeltitle"></p></div>
<h2>If you are a speaker or a publisher</h2>
<p>If you would like a reel removed, or its credit changed, tell us and we will take it down promptly. Please send the link of
the reel (the YouTube link, or the link you were given), who you are, and what you would like done.</p>
<h2>If something is wrong</h2>
<p>A reel that does not play, a name that is spelled wrongly, or a translation that does not match what was said: please tell us
and we will correct it.</p>
<h2>How to reach us</h2>
<p>{{CONTACT}}</p>""",

"privacy.html": """<h1>Privacy</h1>
<p>This site is simple and keeps very little about you.</p>
<ul>
<li><strong>No accounts and no cookies.</strong> You do not sign in, and these pages do not set cookies.</li>
<li><strong>Your choices stay on your device.</strong> Your choice of theme, text size and language, and the reels you save, are kept in your own browser. They are not sent to us.</li>
<li><strong>YouTube.</strong> The reels play in YouTube's player, and the pictures come from YouTube. When a reel plays, YouTube may collect information as described in its own policy. We use YouTube's privacy-enhanced player.</li>
<li><strong>Links.</strong> The Subscribe, Full talk and Share buttons go to YouTube or to your own sharing app.</li>
</ul>
{{COUNTER_NOTE}}
<p>If you have a question about this page, see <a href="contact.html">Takedown and contact</a>.</p>""",
}


def _text(name, ctx):
    os.makedirs(SRC, exist_ok=True)
    p = os.path.join(SRC, name)
    if not os.path.exists(p):
        open(p, "w", encoding="utf-8").write(DEFAULTS[name])
    t = open(p, encoding="utf-8").read()
    for k, v in ctx.items():
        t = t.replace("{{" + k + "}}", v)
    return t


def speakers_body(talks, reels, channel):
    """Group the talks by the speaker named in each reel's credit line (from the data, not guessed)."""
    by = {}
    for t in talks:
        rs = [r for r in reels if r["live"] and r["slug"] == t["slug"]]
        if not rs:
            continue
        credits = [r.get("credit", "") for r in rs if r.get("credit")]
        credit = max(set(credits), key=credits.count) if credits else ""
        m = re.search(r" by (.+?)(?: \((.+)\))?\.?$", credit)
        spk, inst = (m.group(1).strip(), (m.group(2) or "").strip()) if m else ("Speaker not recorded", "")
        key = spk
        e = by.setdefault(key, {"insts": [], "talks": []})
        norm = lambda x: re.sub(r"[^a-z]", "", x.lower())          # the same institution spelled with or without a space
        if inst and norm(inst) not in [norm(i) for i in e["insts"]]:
            e["insts"].append(inst)
        e["talks"].append((t, len(rs), credit))
    out = ['<h1>Speakers and credits</h1><p>Every reel is cut from a talk given by someone else. Here is who spoke, which institution published the talk, and where to hear the full talk. Names and honorifics are written as the publisher gives them.</p>']
    for spk in sorted(by, key=lambda k: -sum(n for _, n, _ in by[k]["talks"])):
        e = by[spk]
        out.append(f'<div class="card"><h2>{H(spk)}</h2>')
        if e["insts"]:
            out.append(f'<p class="mute">{H("; ".join(e["insts"]))}</p>')
        out.append("<ul>")
        for t, n, credit in e["talks"]:
            out.append(f'<li><a href="talks/{t["slug"]}.html">{H(t["name"])}</a> ({n} reel{"s" if n != 1 else ""}) · <a href="{H(t["url"])}" target="_blank" rel="noopener">full talk on YouTube ↗</a></li>')
        out.append("</ul></div>")
    out.append('<p class="mute">If a name or a credit here is wrong, or you would like a talk removed, please <a href="contact.html">tell us</a>.</p>')
    return "\n".join(out), len(by)


def build(talks, reels, outdir, channel, channel_url, contact_email="", goatcounter="", base="", head_fn=None):
    tpl = open(os.path.join(ROOT, ".work", "page_template.html"), encoding="utf-8").read()
    live = [r for r in reels if r["live"]]
    contact = (f'Write to <a href="mailto:{H(contact_email)}">{H(contact_email)}</a>.' if contact_email
               else f'Message the channel through the About tab of <a href="{H(channel_url.rstrip("/"))}/about">{H(channel)} on YouTube</a>.')
    counter = ('<p><strong>Counting visits.</strong> To learn whether these pages are useful, we count visits and button clicks with a '
               'service that sets no cookies and does not keep personal information about you.</p>') if goatcounter else ""
    ctx = {"CHANNEL": H(channel), "CHANNEL_URL": H(channel_url), "CONTACT": contact, "N_REELS": str(len(live)),
           "N_TALKS": str(len({r["slug"] for r in live})), "COUNTER_NOTE": counter}
    spk_body, n_spk = speakers_body(talks, reels, channel)
    pages = {
        "about": ("About these reels", "What these reels are, how they are made, and whose talks they come from.", _text("about.html", ctx), ""),
        "speakers": ("Speakers and credits", "Who spoke in each talk, which institution published it, and where to hear the full talk.", spk_body, ""),
        "contact": ("Takedown and contact", "How a speaker or publisher can ask for a reel to be removed, and how to report a problem.", _text("contact.html", ctx),
                    '<script>(function(){var m=location.hash.match(/reel=([A-Za-z0-9_-]{11})/);if(!m)return;var n=document.getElementById("reelnote");n.hidden=false;'
                    'document.getElementById("reeltitle").innerHTML=\'The reel you were looking at: <a href="https://youtu.be/\'+m[1]+\'">youtu.be/\'+m[1]+"</a>. Please mention this link.";})();</script>'),
        "privacy": ("Privacy", "What this site keeps about you: almost nothing.", _text("privacy.html", ctx), ""),
    }
    for key, (title, desc, body, extra) in pages.items():
        full = f"{title} | {channel}"
        head = ""
        if head_fn:
            head = head_fn(key + ".html", full, desc)
        page = (tpl.replace("__SEO_HEAD__", head).replace("__TITLE__", H(full)).replace("__DESC__", H(desc, quote=True)).replace("__CHANNEL__", H(channel))
                   .replace("__BODY__", body).replace("__EXTRA__", extra))
        for k in ("speakers", "about", "contact"):
            page = page.replace(f"__ON_{k}__", "on" if k == key else "")
        open(os.path.join(outdir, key + ".html"), "w", encoding="utf-8").write(page)
    return list(pages), n_spk, bool(contact_email)

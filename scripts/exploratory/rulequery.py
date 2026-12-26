"""RuleQuery: fills the four slots of SlotQuery with fixed rules, without an LLM (developed on the dev split only)."""
import re


class RuleQuery:
    def __init__(self, ns):  # ns: a fgkb_llm NeuroSymbolic object, used for its linker, lexicon and reasoner
        self.ns, self._forms = ns, {}

    def quality_forms(self, eng, lang):
        cache = self._forms
        if lang not in cache:
            d = {}
            for cid, con in eng.kb.concepts.items():
                if con.semantic_type == "quality" and not cid.startswith("#"):
                    for lem in eng.kb.lemmas(cid, lang):
                        lem = lem.lower()
                        fs = {lem}
                        if lang == "es":
                            fs |= {lem + "s", lem + "es"}
                            if lem.endswith("o"):
                                fs |= {lem[:-1] + x for x in ("a", "os", "as")}
                        for f in fs:
                            d.setdefault(f, cid)
            cache[lang] = d
        return cache[lang]

    def slots(self, it):
        eng, lang = self.ns._engine_for(it), it.lang
        sl = eng.slots(it)
        clause = sl["clause"]
        ents = [m for m in eng.ctx.linker.link(clause, lang) if m.concept in eng.kb and eng._type(m.concept) == "entity"]
        subj = ents[0].concept if ents else (sl["subjects"][0] if sl["subjects"] else None)
        if subj is None:
            return None
        pre, rest = (clause[:ents[0].start], clause[ents[0].end:]) if ents else ("", clause)
        objs = [(m.start, m.concept) for m in eng.ctx.linker.link(rest, lang)
                if m.concept in eng.kb and eng._type(m.concept) in ("entity", "quality") and m.concept != subj]
        forms = self.quality_forms(eng, lang)
        objs += [(m.start(), forms[m.group().lower()]) for m in re.finditer(r"[A-Za-zÀ-ÿ]+", rest) if m.group().lower() in forms]
        obj = max(objs)[1] if objs else ""
        cue_text = pre + " " + rest
        if lang == "en":  # do-support of inverted questions
            cue_text = re.sub(r"^\s*(does|do|did)\b", "", cue_text, flags=re.I)
        cues = [e for e in eng.fuzzy_events(cue_text, lang) if not e.startswith("+BE_")]
        text = f" {pre} {rest} ".lower()
        if cues:
            ef = eng._event_forms(lang)
            pos = {e: min([text.find(" " + f) for f in ef[e] if text.find(" " + f) >= 0] or [999]) for e in cues}
            ev = min(cues, key=lambda e: (pos[e], -max([len(f) for f in ef[e] if f" {f}" in text] or [0])))
            ev = "+COMPRISE_00" if ev == "+HAVE_00" else ev
        else:
            ev = "+BE_02" if obj and eng._type(obj) == "entity" else "+BE_01"
        return {"negated": False, "subject": subj, "event": ev, "object": obj}

    def answer(self, it):
        """(answer, slots); the slots are None when no subject is found."""
        s, eng = self.slots(it), self.ns._engine_for(it)
        if s is None:
            return "undetermined", None
        pred, err = eng.validate(eng.slots_to_query(s))
        return ("undetermined" if err else eng.decide(it, pred)[0]), s

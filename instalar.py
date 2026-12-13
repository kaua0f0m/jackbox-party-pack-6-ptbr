# -*- coding: utf-8 -*-
"""Instalador da traducao PT-BR do The Jackbox Party Pack 6.

Uso:
  python instalar.py                       menu interativo
  python instalar.py --instalar            instala (acha o jogo e o Party Starter sozinho)
  python instalar.py --desinstalar         restaura os arquivos originais
  python instalar.py --pasta "C:\\...\\The Jackbox Party Pack 6" --instalar
  python instalar.py --starter "D:\\...\\The Jackbox Party Starter" --instalar
  python instalar.py --sem-starter --instalar

Como funciona: o instalador le os textos do SEU jogo, troca pelos da traducao (tabelas em files/) e grava de volta.
O Trivia Murder Party 2 usa a traducao OFICIAL pt-BR do "The Jackbox Party Starter" (textos incluidos em files/oficial_tmp2.json,
por decisao do dono do projeto). Se voce tambem tem o Party Starter instalado, o instalador copia da SUA copia a dublagem em
portugues das perguntas, os videos de abertura e as listas de palavras; sem ele, as perguntas ficam sem voz.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import sys

GAME_DIR_NAME = "The Jackbox Party Pack 6"
STARTER_DIR_NAME = "The Jackbox Party Starter"
BACKUP_DIR_NAME = "_backup_ptbr"
MARKER = "instalado.txt"
ADDED = "arquivos_novos.txt"
G = "games/"
GAMES = ["Jokeboat", "Picker", "PushTheButton", "Ridictionary", "RoleModels", "TriviaDeath2"]
KEEP = {"LANGUAGE_NAME"}
SETS = ["ui", "jokeboat", "dict", "ptb", "rm_pop", "rm_sit", "rm_data", "tmp2_q", "tmp2_final", "tmp2_misc"]
ANSWER_FIELDS = {"altSpellings", "alt"}


def base_dir():
    return getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))


FILES_DIR = os.path.join(base_dir(), "files")

# arquivo (nome) -> (conjunto, campos traduziveis)
RULES = {
    "Jokeboat": ("jokeboat", {
        **{f"Jokeboat{n}.jet": {"topic"} for n in ["Animal", "Brand", "Food", "Location", "Object", "Person", "Things", "CatchphraseFill", "Catchphrase"]},
        "JokeboatCaptainLog.jet": {"log"}, "JokeboatCaptainLogFinal.jet": {"log"},
        "JokeboatSetup.jet": {"setup", "punchline", "decoys"}}),
    "Ridictionary": ("dict", {f"Ridictionary{n}.jet": {"topic"} for n in ["SingleWords", "SingleWordsDefinitions", "Slang", "SlangDefinitions"]}),
    "PushTheButton": ("ptb", {}),
    "RoleModels": (None, {
        "RMDataAnalysis.jet": ("rm_data", {"prompt"}),
        "RMPopCulturePrompt.jet": ("rm_pop", {"category", "prompt", "name", "short", "question", "correct", "altSpellings"}),
        "RMSituationalPrompt.jet": ("rm_sit", {"category", "prompt", "name", "short", "question", "correct", "altSpellings"})}),
    "TriviaDeath2": (None, {
        "QuiplashContent.jet": ("tmp2_misc", {"prompt"}),
        "TDDictation.jet": ("tmp2_misc", {"text"}),
        "TDMindMeld.jet": ("tmp2_misc", {"text", "answer", "alt"}),
        "TDSequel.jet": ("tmp2_misc", {"main", "sub", "playerNamePrefix"}),
        "TDFinalRound.jet": ("tmp2_final", {"text"}),
        **{f"TD{n}.jet": ("tmp2_q", {"text", "questionAudio", "introAudio"}) for n in
           ["Question", "QuestionBomb", "QuestionGhost", "QuestionHat", "QuestionKnife", "QuestionMadness", "QuestionWig"]}}),
}
CRED = re.compile(r"(<font color='#ffffff'>)([^<]+)(</font>)")


# ---------------------------------------------------------------- busca na Steam
def steam_roots():
    roots = []
    try:
        import winreg
        for hive, key, val in (
            (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam", "InstallPath"),
        ):
            try:
                with winreg.OpenKey(hive, key) as k:
                    roots.append(winreg.QueryValueEx(k, val)[0])
            except OSError:
                pass
    except ImportError:
        pass
    roots += [r"C:\Program Files (x86)\Steam", r"C:\Program Files\Steam"]
    out = []
    for r in roots:
        r = os.path.normpath(r)
        if os.path.isdir(r) and r.lower() not in [o.lower() for o in out]:
            out.append(r)
    return out


def library_folders():
    libs = []
    for root in steam_roots():
        libs.append(root)
        vdf = os.path.join(root, "steamapps", "libraryfolders.vdf")
        try:
            with open(vdf, encoding="utf-8", errors="replace") as f:
                txt = f.read()
        except OSError:
            continue
        for m in re.finditer(r'"path"\s+"([^"]+)"', txt):
            libs.append(m.group(1).replace("\\\\", "\\"))
    seen, out = set(), []
    for l in libs:
        l = os.path.normpath(l)
        if l.lower() not in seen:
            seen.add(l.lower())
            out.append(l)
    return out


def is_game_dir(p):
    return os.path.isdir(os.path.join(p, "games", "TriviaDeath2")) and os.path.isdir(os.path.join(p, "games", "RoleModels"))


def starter_content(p):
    """pasta ...\\games\\triviadeath2 do Party Starter (com o pt-BR oficial) ou None"""
    for c in (p, os.path.join(p, "games", "triviadeath2")):
        if os.path.isfile(os.path.join(c, "content", "pt-BR", "TDQuestion.jet")):
            return c
    return None


def find_in_steam(name, test):
    for lib in library_folders():
        p = os.path.join(lib, "steamapps", "common", name)
        if test(p):
            return p
    return None


# ---------------------------------------------------------------- utilitarios de arquivo
def rd(p):
    with open(p, "rb") as f:
        return json.loads(f.read().decode("utf-8-sig"))


def bom(p):
    with open(p, "rb") as f:
        return f.read(3) == b"\xef\xbb\xbf"


def endnl(p):
    with open(p, "rb") as f:
        return "\n" if f.read().rstrip(b" \t").endswith(b"\n") else ""


def dump(j, indent, ascii_, b, nl):
    s = json.dumps(j, ensure_ascii=ascii_, indent=indent, separators=(",", ": ") if indent else (",", ":")) + nl
    return (b"\xef\xbb\xbf" if b else b"") + s.encode("utf-8")


def need(s):
    return isinstance(s, str) and s.strip() != "" and s.strip().lower() not in ("none", "null", "true", "false") \
        and re.search(r"[A-Za-z]", s) is not None


def h(x):
    return hashlib.sha1(x.encode("utf-8")).hexdigest()[:14]


class Tabelas:
    """traducoes indexadas pelo hash do texto original (o repositorio nao guarda o texto em ingles)"""

    def __init__(self):
        self.d = {}
        for name in SETS:
            p = os.path.join(FILES_DIR, f"tr_{name}.json")
            if os.path.isfile(p):
                with open(p, encoding="utf-8") as f:
                    for k, v in json.load(f).items():
                        self.d.setdefault(k, v)

    def get(self, x):
        return self.d.get(h(x))


class Instalacao:
    def __init__(self, game, starter, usar_starter=True):
        self.game = game
        self.bk = os.path.join(game, BACKUP_DIR_NAME)
        self.starter = starter if usar_starter else None
        self.tr = Tabelas()
        self.added = set()
        self.nwrite = 0
        self._sm = {}
        self.of = {"items": {}, "data": {}, "loc": {}, "wordlists": {}}
        pf = os.path.join(FILES_DIR, "oficial_tmp2.json")
        if os.path.isfile(pf):
            with open(pf, encoding="utf-8") as f:
                self.of = json.load(f)
        self.cov = 0
        self.aud = 0

    # origem: backup (se ja instalou) ou o proprio jogo
    def orig(self, rel):
        b = os.path.join(self.bk, rel)
        return b if os.path.isfile(b) else os.path.join(self.game, rel)

    def put(self, rel, data=None, src=None):
        dst = os.path.join(self.game, rel)
        bak = os.path.join(self.bk, rel)
        if os.path.isfile(dst):
            if not os.path.exists(bak):
                os.makedirs(os.path.dirname(bak), exist_ok=True)
                shutil.copy2(dst, bak)
        else:
            self.added.add(rel.replace("\\", "/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if src is not None:
            shutil.copyfile(src, dst)
        else:
            with open(dst, "wb") as f:
                f.write(data)
        self.nwrite += 1

    def T(self, x):
        return self.tr.get(x)

    # ---- Party Starter
    def starter_map(self, typ):
        if typ in self._sm:
            return self._sm[typ]
        m = {}
        if not self.starter:
            for b, it in self.of["items"].get(typ, {}).items():
                m[b] = (it, None)
        if self.starter:
            base = os.path.join(self.starter, "content", "pt-BR")
            p = os.path.join(base, typ + ".jet")
            if os.path.isfile(p):
                for it in rd(p)["content"]:
                    oid = str(it["id"])
                    b = re.sub(r"^TR-", "", re.sub(r"_pt-BR$", "", oid))
                    d = os.path.join(base, typ, oid)
                    m[b] = (it, d if os.path.isdir(d) else None)
        self._sm[typ] = m
        return m

    def official_data(self, typ, iid):
        """(data.jet oficial pt-BR, pasta com os audios | None): da copia do Party Starter ou do conteudo embutido"""
        if self.starter:
            d = self.starter_map(typ).get(iid, (None, None))[1]
            if d and os.path.isfile(os.path.join(d, "data.jet")):
                return rd(os.path.join(d, "data.jet")), d
        j = self.of["data"].get(typ, {}).get(iid)
        return (json.loads(json.dumps(j)), None) if j is not None else None

    def loc_files(self):
        out = ["Localization.json"] + [f"{G}{g}/Localization.json" for g in GAMES]
        return [f for f in out if os.path.isfile(os.path.join(self.game, f))]

    def credits(self):
        return [f"{G}{g}/Credits.html" for g in GAMES if os.path.isfile(os.path.join(self.game, G, g, "Credits.html"))]

    def content_files(self):
        out = []
        for g, (gset, files) in RULES.items():
            d = os.path.join(self.game, G, g, "content")
            if not os.path.isdir(d):
                continue
            for fn in sorted(os.listdir(d)):
                p = os.path.join(d, fn)
                if fn.endswith(".jet") and fn != "manifest.jet" and "Tuneables" not in fn and "Mirror" not in fn:
                    if g == "PushTheButton":
                        out.append(("ptb", f"{G}{g}/content/{fn}", {"__ptb__"}))
                    elif fn in files:
                        s, f = (gset, files[fn]) if gset else files[fn]
                        out.append((s, f"{G}{g}/content/{fn}", f))
                elif os.path.isdir(p):
                    if g == "PushTheButton":
                        s = "ptb"
                    elif g == "RoleModels":
                        s = files[fn + ".jet"][0] if fn + ".jet" in files else "rm_pop"
                    elif g == "TriviaDeath2":
                        s = files[fn + ".jet"][0] if fn + ".jet" in files else None
                    else:
                        s = gset
                    if not s:
                        continue
                    for it in sorted(os.listdir(p)):
                        if os.path.isfile(os.path.join(p, it, "data.jet")):
                            out.append((s, f"{G}{g}/content/{fn}/{it}/data.jet", None))
        return out

    @staticmethod
    def is_td(rel):
        return rel.startswith(G + "TriviaDeath2/content/")

    @staticmethod
    def td_type(rel):
        r = rel.split("/")
        return r[3][:-4] if r[3].endswith(".jet") else r[3]

    # ---- trocas de texto
    def walk(self, o, fields, fn, key=None):
        if isinstance(o, dict):
            return {k: self.walk(v, fields, fn, k) for k, v in o.items()}
        if isinstance(o, list):
            r = []
            for v in o:
                if isinstance(v, str):
                    if key in fields and need(v):
                        y = fn(v, key)
                        r.extend(y) if isinstance(y, list) else r.append(y)
                    else:
                        r.append(v)
                else:
                    r.append(self.walk(v, fields, fn, key))
            return r
        if isinstance(o, str) and key in fields and need(o):
            return fn(o, key)
        return o

    @staticmethod
    def datajet(j, fn):
        for f in j.get("fields", []):
            if f.get("t") == "S" and need(f.get("v")) and not re.match(r"Alien.*Adult", f.get("n", "")):
                f["v"] = fn(f["v"], f["n"])
            elif f.get("t") == "A" and need(f.get("s")):
                f["s"] = fn(f["s"], f["n"])
        return j

    def add_orig(self, new, old):
        """resposta correta traduzida: a original em ingles continua valendo como alternativa"""
        if isinstance(new, dict):
            for ck, ak in (("correct", "altSpellings"), ("answer", "alt")):
                if isinstance(new.get(ck), str) and isinstance(old.get(ck), str) and new[ck] != old[ck]:
                    alts = new.setdefault(ak, [])
                    if old[ck].lower() not in [a.lower() for a in alts if isinstance(a, str)]:
                        alts.append(old[ck])
            for k in new:
                if k in old:
                    self.add_orig(new[k], old[k])
        elif isinstance(new, list) and isinstance(old, list):
            for a, b in zip(new, old):
                self.add_orig(a, b)

    @staticmethod
    def _n(x):
        return x.replace("\u2019", "'") if isinstance(x, str) else x

    # ---- instalacao
    def instalar(self):
        for lf in self.loc_files():
            p = self.orig(lf)
            j = rd(p)
            is_t2 = lf.startswith(G + "TriviaDeath2/")
            for k, v in list(j["table"]["en"].items()):
                if k in KEEP:
                    continue
                if isinstance(v, list):
                    j["table"]["en"][k] = [(self.T(x) or x) if isinstance(x, str) else x for x in v]
                elif isinstance(v, str) and self.T(v):
                    j["table"]["en"][k] = self.T(v)
            self.put(lf, dump(j, 1, False, bom(p), endnl(p)))
        lb = G + "TriviaDeath2/leaderboards.jet"
        if os.path.isfile(os.path.join(self.game, lb)):
            p = self.orig(lb)
            j = self.walk(rd(p), {"name", "description"}, lambda s, k: self.T(s) or s)
            self.put(lb, dump(j, 4, False, bom(p), endnl(p)))
        for cf in self.credits():
            p = self.orig(cf)
            with open(p, "rb") as f:
                raw = f.read()
            t = raw.decode("utf-8-sig")
            t = CRED.sub(lambda m: m.group(1) + (self.T(m.group(2)) or m.group(2)) + m.group(3), t)
            self.put(cf, (b"\xef\xbb\xbf" if raw[:3] == b"\xef\xbb\xbf" else b"") + t.encode("utf-8"))
        for s, rel, fields in self.content_files():
            if fields == {"__ptb__"}:
                continue
            t2 = self.is_td(rel)
            p = self.orig(rel)
            j = rd(p)
            sm = self.starter_map(self.td_type(rel)) if t2 else {}
            if fields is None:
                iid = rel.split("/")[-2]
                od = self.official_data(self.td_type(rel), iid) if t2 else None
                if od:
                    j, src = od
                    if src is None:       # sem a copia do Party Starter: sem os audios dublados, a pergunta fica muda
                        for f in j.get("fields", []):
                            if f.get("n") in ("HasQ", "HasIntro"):
                                f["v"] = "false"
                    self.put(rel, dump(j, None, True, bom(p), endnl(p)))
                    dd = os.path.dirname(rel)
                    if src:
                        for fn in os.listdir(src):
                            if fn != "data.jet":
                                self.put(dd + "/" + fn, src=os.path.join(src, fn))
                                self.aud += 1
                    self.cov += 1
                    continue
                j = self.datajet(j, lambda x, k: self.T(x) or x)
                if t2:        # sem item oficial no Party Starter: a pergunta fica MUDA (sem voz em ingles)
                    for f in j.get("fields", []):
                        if f.get("n") == "HasQ":
                            f["v"] = "false"
                self.put(rel, dump(j, None, True, bom(p), endnl(p)))
            else:
                def fn(x, k):
                    v = self.T(x)
                    if not v:
                        return x
                    if k in ANSWER_FIELDS:
                        out = [a.strip() for a in v.split("||") if a.strip()]
                        if x.lower() not in [o.lower() for o in out]:
                            out.append(x)
                        return out
                    return v
                j = self.walk(j, fields, fn)
                for it in (j.get("content") or []) if sm else []:
                    o = sm.get(str(it.get("id")))
                    if o:
                        for k in set(fields) | {"choices", "answers"}:
                            if k in o[0]:
                                it[k] = o[0][k]
                        self.cov += 1
                if "correct" in fields or "answer" in fields:
                    self.add_orig(j, rd(p))
                self.put(rel, dump(j, 4, False, bom(p), endnl(p)))
        self.starter_extras()

    def starter_extras(self):
        """Localization do TMP2 (por chave), listas de palavras e videos de abertura dublados (oficial pt-BR)"""
        td = G + "TriviaDeath2/"
        lf = td + "Localization.json"
        if os.path.isfile(os.path.join(self.game, lf)):
            p = self.orig(lf)
            j = rd(os.path.join(self.game, lf))          # ja traduzido pela tabela
            bk = rd(p)["table"]["en"]
            sl = os.path.join(self.starter, "Localization.json") if self.starter else None
            if sl and os.path.isfile(sl):
                S = rd(sl)["table"]
                off = {k: S["pt-BR"][k] for k in bk if k in S["en"] and k not in KEEP and self._n(S["en"][k]) == self._n(bk[k]) and S["pt-BR"].get(k)}
            else:
                off = {k: v[1] for k, v in self.of["loc"].items() if k in bk and isinstance(bk[k], str) and h(self._n(bk[k])) == v[0]}
            for k in list(j["table"]["en"]):
                if k in off and k not in KEEP:
                    j["table"]["en"][k] = off[k]
            self.put(lf, dump(j, 1, False, bom(p), endnl(p)))
        for nm in ("Password", "Rules"):
            s = os.path.join(self.starter, "wordlists", f"wordlist{nm}_pt-BR.txt") if self.starter else None
            if s and os.path.isfile(s):
                self.put(td + f"wordlist{nm}.txt", src=s)
            elif nm in self.of["wordlists"]:
                self.put(td + f"wordlist{nm}.txt", base64.b64decode(self.of["wordlists"][nm]))
        vd = os.path.join(self.starter, "videos", "pt-BR") if self.starter else None
        if vd and os.path.isdir(vd):
            for f in os.listdir(vd):
                if os.path.isfile(os.path.join(self.game, td, "videos", f)):
                    self.put(td + "videos/" + f, src=os.path.join(vd, f))
                    self.aud += 1

    def finalizar(self):
        os.makedirs(self.bk, exist_ok=True)
        ap = os.path.join(self.bk, ADDED)
        antigos = set()
        if os.path.isfile(ap):
            with open(ap, encoding="utf-8") as f:
                antigos = {l.strip() for l in f if l.strip()}
        with open(ap, "w", encoding="utf-8") as f:
            f.write("\n".join(sorted(antigos | self.added)) + "\n")
        with open(os.path.join(self.bk, MARKER), "w", encoding="utf-8") as f:
            f.write("Backup dos arquivos originais (ingles) feito pelo instalador PT-BR.\n"
                    "Para voltar ao ingles, rode o instalador e escolha 'Desinstalar'.\n")


def instalar(game, starter, usar_starter):
    if not os.path.isdir(FILES_DIR) or not any(n.startswith("tr_") for n in os.listdir(FILES_DIR)):
        raise SystemExit("ERRO: pasta 'files' nao encontrada ao lado do instalador.")
    ins = Instalacao(game, starter, usar_starter)
    ja = os.path.isfile(os.path.join(ins.bk, MARKER))
    if usar_starter and not starter:
        print("\nAVISO: 'The Jackbox Party Starter' nao encontrado. O texto do Trivia Murder Party 2 sera instalado em portugues,")
        print("       mas as perguntas ficam SEM VOZ. Instale o Party Starter (Steam) e rode o instalador de novo para ganhar a dublagem.")
    ins.instalar()
    ins.finalizar()
    print(f"\nPronto! {ins.nwrite} arquivos gravados" + (" (reinstalacao)." if ja else f"; originais salvos em {BACKUP_DIR_NAME}\\."))
    print(f"Trivia Murder Party 2: {ins.cov} itens com a traducao oficial pt-BR; "
          + (f"{ins.aud} audios/videos dublados copiados do Party Starter." if ins.starter else "sem dublagem (Party Starter nao usado)."))


def desinstalar(game):
    bdir = os.path.join(game, BACKUP_DIR_NAME)
    if not os.path.isdir(bdir):
        raise SystemExit("Nao achei o backup (_backup_ptbr). A traducao nao parece instalada.\n"
                         "Se precisar, use 'Verificar integridade dos arquivos' na Steam.")
    restored = 0
    for dp, _, fns in os.walk(bdir):
        for fn in fns:
            src = os.path.join(dp, fn)
            rel = os.path.relpath(src, bdir)
            if rel in (MARKER, ADDED):
                continue
            dst = os.path.join(game, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
            restored += 1
    removed = 0
    ap = os.path.join(bdir, ADDED)
    if os.path.isfile(ap):
        with open(ap, encoding="utf-8") as f:
            for rel in (l.strip() for l in f):
                if rel and os.path.isfile(os.path.join(game, rel)):
                    os.remove(os.path.join(game, rel))
                    removed += 1
    shutil.rmtree(bdir)
    print(f"\nPronto! {restored} arquivos originais restaurados ({removed} arquivos novos removidos). O jogo voltou ao ingles.")


# ---------------------------------------------------------------- interface
def ask_path():
    while True:
        p = input("Cole o caminho da pasta 'The Jackbox Party Pack 6' (ou Enter para sair): ").strip().strip('"')
        if not p:
            raise SystemExit(0)
        if is_game_dir(p):
            return p
        print("Essa pasta nao parece ser a do Party Pack 6. Tente de novo.")


def main():
    ap = argparse.ArgumentParser(description="Traducao PT-BR do The Jackbox Party Pack 6")
    ap.add_argument("--pasta", help="pasta do jogo (se nao informar, procura na Steam)")
    ap.add_argument("--starter", help="pasta do The Jackbox Party Starter (se nao informar, procura na Steam)")
    ap.add_argument("--sem-starter", action="store_true", help="nao usar a copia do Party Starter (TMP2 em portugues, mas sem dublagem)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--instalar", action="store_true")
    g.add_argument("--desinstalar", action="store_true")
    a = ap.parse_args()
    interactive = not (a.instalar or a.desinstalar)

    print("=" * 60)
    print(" The Jackbox Party Pack 6 - Traducao PT-BR")
    print("=" * 60)

    if a.pasta:
        game = a.pasta
        if not is_game_dir(game):
            raise SystemExit(f"ERRO: '{game}' nao parece ser a pasta do Party Pack 6.")
    else:
        game = find_in_steam(GAME_DIR_NAME, is_game_dir)
        if game:
            print(f"Jogo encontrado em:\n  {game}")
        elif interactive:
            print("Nao achei o jogo automaticamente.")
            game = ask_path()
        else:
            raise SystemExit("ERRO: jogo nao encontrado. Use --pasta \"caminho\".")

    starter = None
    if not a.sem_starter and not a.desinstalar:
        if a.starter:
            starter = starter_content(a.starter)
            if not starter:
                raise SystemExit(f"ERRO: '{a.starter}' nao parece ser a pasta do Party Starter.")
        else:
            sp = find_in_steam(STARTER_DIR_NAME, lambda p: starter_content(p) is not None)
            starter = starter_content(sp) if sp else None
        print("Party Starter: " + (f"encontrado ({starter})" if starter else "nao encontrado"))

    if interactive:
        installed = os.path.isdir(os.path.join(game, BACKUP_DIR_NAME))
        print(f"\nStatus: traducao {'INSTALADA' if installed else 'nao instalada'}\n")
        print("  1) Instalar / atualizar traducao PT-BR")
        print("  2) Desinstalar (voltar ao ingles)")
        print("  0) Sair")
        op = input("\nEscolha: ").strip()
        if op == "1":
            a.instalar = True
        elif op == "2":
            a.desinstalar = True
        else:
            return

    try:
        if a.instalar:
            instalar(game, starter, not a.sem_starter)
        else:
            desinstalar(game)
    except PermissionError as e:
        raise SystemExit(f"\nERRO de permissao: {e}\n"
                         "Feche o jogo e tente executar o instalador como administrador.")


if __name__ == "__main__":
    try:
        main()
    finally:
        if len(sys.argv) == 1:
            try:
                input("\nAperte Enter para fechar...")
            except EOFError:
                pass

#!/usr/bin/env python3
"""Taxonomia dos fluxos n8n: checa e aplica nomes de fluxos, nós e etiquetas.

Padrão completo em ../references/taxonomia-n8n.md. Só biblioteca padrão; roda em qualquer máquina
que alcance a API do n8n.

Configuração (variáveis de ambiente; nenhuma tem valor padrão real):
    N8N_BASE               URL da API, obrigatória. Ex.: https://n8n.exemplo.com/api/v1
    N8N_API_KEY            chave da API (segredo). Alternativa: N8N_API_KEY_FILE com o caminho de um
                           arquivo que contém só a chave.
    N8N_TAXONOMIA_BACKUPS  pasta dos backups (padrão: ./n8n-taxonomia-backups)
    N8N_AREAS              JSON {"COD": "area"} para trocar as áreas do padrão de nomes
                           (padrão: ATD, VND, MKT, CNT, DAD, INF, UTL, TST)

    python3 n8n_taxonomia.py checar                       # relatório de conformidade (só leitura)
    python3 n8n_taxonomia.py aplicar mapa.json            # simulação: mostra o que mudaria
    python3 n8n_taxonomia.py aplicar mapa.json --executar # backup → renomeia → reativa → confere
    python3 n8n_taxonomia.py desfazer /opt/backups/n8n-taxonomia/<carimbo>

mapa.json: {"fluxos": {"<id>": {"nome": "ATD-01 · …", "tags": ["area:atendimento", …],
                                "nos": {"Nome antigo": "Nome novo", …}}}}
Renomear nó reescreve as referências $('…'), $node[…] e $items(…) em todos os parâmetros, as
conexões e o pinData — sem isso o fluxo quebra em silêncio na próxima execução.
"""
import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("N8N_BASE", "").rstrip("/")
BACKUPS = os.environ.get("N8N_TAXONOMIA_BACKUPS", "./n8n-taxonomia-backups")

AREAS = {"ATD": "atendimento", "VND": "vendas", "MKT": "marketing", "CNT": "conteudo",
         "DAD": "dados", "INF": "infra", "UTL": "utilitario", "TST": "teste"}
if os.environ.get("N8N_AREAS"):
    try:
        AREAS = dict(json.loads(os.environ["N8N_AREAS"]))
    except (ValueError, TypeError):
        sys.exit("N8N_AREAS inválida: use JSON no formato {\"ATD\": \"atendimento\"}")
GATILHOS = {"webhook", "agenda", "erro", "subfluxo", "manual", "evento"}
ESTADOS = {"producao", "rascunho", "pausado", "descontinuado"}
FLAGS = {"usa-ia"}
NOME_FLUXO = re.compile(r"^(?P<area>[A-Z]{3})-(?P<num>\d{2}) · (?P<assunto>[^·]+?) · (?P<acao>[^·]+)$")
PADRAO_N8N = re.compile(r"^(HTTP Request|Code|If|Switch|Edit Fields|Set|Webhook|Merge|Wait|Filter|"
                        r"Schedule Trigger|Execute Workflow|When clicking .*|No Operation.*|Postgres|"
                        r"Sticky Note|Data table|Send Email|Function|Item Lists)\d*$", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
LIMITE_NO = 40


def chave():
    k = os.environ.get("N8N_API_KEY")
    arq = os.environ.get("N8N_API_KEY_FILE")
    if not k and arq and os.path.exists(arq):
        k = open(arq, encoding="utf-8").read().strip()
    if not k:
        sys.exit("sem chave: defina N8N_API_KEY (ou N8N_API_KEY_FILE com o caminho de um arquivo com a chave)")
    return k


def api(metodo, caminho, dados=None):
    if not BASE:
        sys.exit("sem endereço: defina N8N_BASE, por exemplo https://n8n.exemplo.com/api/v1")
    req = urllib.request.Request(BASE + caminho, method=metodo,
                                 data=json.dumps(dados).encode() if dados is not None else None,
                                 headers={"X-N8N-API-KEY": chave(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            corpo = r.read()
            return r.status, (json.loads(corpo) if corpo else {})
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read() or b"{}")
        except ValueError:
            return e.code, {}


def todos_fluxos():
    st, d = api("GET", "/workflows?limit=250")
    if st != 200:
        sys.exit(f"ERRO {st} ao listar fluxos: {d}")
    return d["data"]


# ------------------------------------------------------------------ regras
def tipo_curto(n):
    return n["type"].split(".")[-1]


def problemas_no(n):
    nome, t = n["name"], tipo_curto(n)
    p = []
    if PADRAO_N8N.match(nome):
        p.append("nome padrão do n8n")
    if len(nome) > LIMITE_NO:
        p.append(f"mais de {LIMITE_NO} caracteres")
    if EMOJI.search(nome):
        p.append("emoji")
    if nome[:1] != nome[:1].upper():
        p.append("começa com minúscula")
    gatilho = t.lower().endswith("trigger") or t == "webhook"
    if gatilho and not nome.startswith("Quando "):
        p.append("gatilho deve começar com 'Quando'")
    if t in ("if", "switch", "filter") and not nome.endswith("?"):
        p.append("decisão deve terminar com '?'")
    if t in ("httpRequest", "postgres", "mySql", "emailSend") and not re.search(r"\([^)]+\)$", nome):
        p.append("chamada externa deve terminar com '(Sistema)'")
    if t in ("executeWorkflow",) and not nome.startswith("Chama "):
        p.append("chamada de sub-fluxo deve começar com 'Chama'")
    if t == "stickyNote" and not nome.startswith("Nota · "):
        p.append("anotação deve começar com 'Nota · '")
    return p


def problemas_fluxo(w):
    p = []
    m = NOME_FLUXO.match(w["name"])
    tags = {t["name"] for t in w.get("tags", [])}
    if not m:
        p.append("nome fora do padrão 'ÁREA-NN · Assunto · Ação'")
    elif m["area"] not in AREAS:
        p.append(f"área {m['area']} desconhecida")
    elif f"area:{AREAS[m['area']]}" not in tags:
        p.append(f"falta a etiqueta area:{AREAS[m['area']]}")
    for faceta, validos in (("gatilho", GATILHOS), ("estado", ESTADOS)):
        achadas = [t.split(":", 1)[1] for t in tags if t.startswith(faceta + ":")]
        if len(achadas) != 1:
            p.append(f"precisa de exatamente uma etiqueta {faceta}:*")
        elif achadas[0] not in validos:
            p.append(f"{faceta}:{achadas[0]} fora da lista")
    for t in tags:
        if ":" not in t and t not in FLAGS:
            p.append(f"etiqueta '{t}' sem faceta")
    for n in w["nodes"]:
        if tipo_curto(n) == "webhook":
            caminho = str(n["parameters"].get("path", ""))
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9A-Z_]+)*", caminho):
                p.append(f"caminho de webhook '{caminho}' fora do kebab-case")
    return p


def checar():
    total = erros = 0
    vistos = {}
    for w in sorted(todos_fluxos(), key=lambda x: x["name"]):
        pf = problemas_fluxo(w)
        m = NOME_FLUXO.match(w["name"])
        if m:
            codigo = f"{m['area']}-{m['num']}"
            if codigo in vistos:
                pf.append(f"código {codigo} repetido (também em {vistos[codigo]})")
            vistos[codigo] = w["id"]
        pn = [(n["name"], x) for n in w["nodes"] for x in problemas_no(n)]
        total += 1 + len(w["nodes"])
        erros += len(pf) + len(pn)
        marca = "ok " if not pf and not pn else "!! "
        print(f"{marca}{w['name']}  [{w['id']}]  {'ativo' if w['active'] else 'inativo'}  "
              f"etiquetas={sorted(t['name'] for t in w.get('tags', []))}")
        for x in pf:
            print(f"     fluxo: {x}")
        for nome, x in pn:
            print(f"     nó '{nome}': {x}")
    print(f"\n{total} nomes conferidos (fluxos + nós), {erros} problema(s).")
    return 0 if erros == 0 else 1


# ------------------------------------------------------------------ renomear
def reescrever_refs(texto, mapa):
    if not mapa or not isinstance(texto, str) or "$" not in texto:
        return texto
    nomes = "|".join(re.escape(k) for k in sorted(mapa, key=len, reverse=True))
    padroes = [
        re.compile(r"(\$\(\s*)(['\"])(" + nomes + r")\2(\s*\))"),
        re.compile(r"(\$node\[\s*)(['\"])(" + nomes + r")\2(\s*\])"),
        re.compile(r"(\$items\(\s*)(['\"])(" + nomes + r")\2(\s*[,)])"),
    ]
    for pad in padroes:
        texto = pad.sub(lambda m: m.group(1) + m.group(2) + mapa[m.group(3)] + m.group(2) + m.group(4), texto)
    return texto


def percorrer(obj, mapa):
    if isinstance(obj, dict):
        return {k: percorrer(v, mapa) for k, v in obj.items()}
    if isinstance(obj, list):
        return [percorrer(v, mapa) for v in obj]
    return reescrever_refs(obj, mapa)


def renomear_fluxo(w, novo_nome, mapa):
    existentes = {n["name"] for n in w["nodes"]}
    faltam = [k for k in mapa if k not in existentes]
    if faltam:
        raise ValueError(f"nós inexistentes no mapa: {faltam}")
    finais = [mapa.get(n["name"], n["name"]) for n in w["nodes"]]
    if len(set(finais)) != len(finais):
        raise ValueError("o mapa gera nomes de nó repetidos")
    nos = []
    for n in w["nodes"]:
        n = dict(n)
        n["parameters"] = percorrer(n.get("parameters", {}), mapa)
        n["name"] = mapa.get(n["name"], n["name"])
        nos.append(n)
    conexoes = {}
    for origem, saidas in w.get("connections", {}).items():
        novas = {}
        for tipo, ramos in saidas.items():
            novas[tipo] = [[dict(c, node=mapa.get(c["node"], c["node"])) for c in (ramo or [])] for ramo in ramos]
        conexoes[mapa.get(origem, origem)] = novas
    pin = {mapa.get(k, k): v for k, v in (w.get("pinData") or {}).items()}
    return {"name": novo_nome or w["name"], "nodes": nos, "connections": conexoes,
            "settings": w.get("settings") or {}, **({"pinData": pin} if pin else {})}


def refs_antigas(corpo, antigos):
    sobra = []
    texto = json.dumps(corpo["nodes"], ensure_ascii=False)
    for a in antigos:
        for f in (f"$('{a}')", f'$("{a}")', f"$node[\"{a}\"]", f"$node['{a}']"):
            if f in texto:
                sobra.append(f)
    return sobra


def ids_de_tags(nomes):
    st, d = api("GET", "/tags?limit=250")
    existentes = {t["name"]: t["id"] for t in d.get("data", [])}
    ids = []
    for nome in nomes:
        if nome not in existentes:
            st, t = api("POST", "/tags", {"name": nome})
            if st not in (200, 201):
                raise RuntimeError(f"ERRO {st} ao criar etiqueta {nome}: {t}")
            existentes[nome] = t["id"]
            print(f"   etiqueta criada: {nome}")
        ids.append({"id": existentes[nome]})
    return ids


def gravar(wid, corpo, tags, ativo):
    st, r = api("PUT", f"/workflows/{wid}", corpo)
    if st != 200:
        raise RuntimeError(f"ERRO {st} ao gravar {wid}: {r.get('message')}")
    if tags is not None:
        st, r = api("PUT", f"/workflows/{wid}/tags", ids_de_tags(tags))
        if st != 200:
            raise RuntimeError(f"ERRO {st} nas etiquetas de {wid}: {r}")
    if ativo:
        st, r = api("POST", f"/workflows/{wid}/activate")
        if st != 200:
            raise RuntimeError(f"ERRO {st} ao reativar {wid}: {r.get('message')}")


def aplicar(caminho_mapa, executar):
    mapa = json.load(open(caminho_mapa, encoding="utf-8"))["fluxos"]
    fluxos = {w["id"]: w for w in todos_fluxos()}
    pasta = None
    if executar:
        pasta = os.path.join(BACKUPS, datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
        os.makedirs(pasta, exist_ok=True)
    falhas = 0
    for wid, alvo in mapa.items():
        if wid not in fluxos:
            print(f"!! {wid}: fluxo não existe"); falhas += 1; continue
        w = fluxos[wid]
        nos = alvo.get("nos", {})
        try:
            corpo = renomear_fluxo(w, alvo.get("nome"), nos)
        except ValueError as e:
            print(f"!! {w['name']}: {e}"); falhas += 1; continue
        sobra = refs_antigas(corpo, nos)
        print(f"== {w['name']}\n   → {corpo['name']}")
        for a, b in nos.items():
            print(f"     {a}  →  {b}")
        print(f"   etiquetas → {alvo.get('tags')}")
        if sobra:
            print(f"!! referências antigas restantes: {sobra}"); falhas += 1; continue
        if not executar:
            continue
        json.dump(w, open(os.path.join(pasta, f"{wid}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        try:
            gravar(wid, corpo, alvo.get("tags"), w["active"])
        except RuntimeError as e:
            print(f"!! {e}"); falhas += 1; continue
        st, novo = api("GET", f"/workflows/{wid}")
        ok = (novo["name"] == corpo["name"] and len(novo["nodes"]) == len(w["nodes"])
              and novo["active"] == w["active"] and not refs_antigas(novo, nos)
              and {n["name"] for n in novo["nodes"]} == {n["name"] for n in corpo["nodes"]})
        print(f"   conferido: {'ok' if ok else 'DIVERGENTE'} · ativo={novo['active']}")
        falhas += 0 if ok else 1
    if pasta:
        print(f"\nbackup: {pasta}  (desfazer: python3 {sys.argv[0]} desfazer {pasta})")
    print("simulação — nada gravado; repita com --executar" if not executar else f"{falhas} falha(s)")
    return 1 if falhas else 0


def desfazer(pasta):
    for arq in sorted(os.listdir(pasta)):
        if not arq.endswith(".json"):
            continue
        w = json.load(open(os.path.join(pasta, arq), encoding="utf-8"))
        corpo = {"name": w["name"], "nodes": w["nodes"], "connections": w["connections"], "settings": w.get("settings") or {}}
        gravar(w["id"], corpo, [t["name"] for t in w.get("tags", [])], w["active"])
        print(f"restaurado: {w['name']}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] in (["-h"], ["--help"]):
        print(__doc__)
        sys.exit(0)
    if a[:1] == ["checar"]:
        sys.exit(checar())
    if a[:1] == ["aplicar"] and len(a) >= 2:
        sys.exit(aplicar(a[1], "--executar" in a))
    if a[:1] == ["desfazer"] and len(a) == 2:
        sys.exit(desfazer(a[1]))
    sys.exit(__doc__)

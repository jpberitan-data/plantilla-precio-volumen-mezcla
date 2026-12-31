"""Funciones para generar un proyecto Power BI (.pbip: modelo TMDL + informe PBIR) desde Python.
Mismo esquema que los demás tableros de la serie «Kilos y pesos». Después de generar, correr aplicar_marca.py.
"""
import os, json, uuid, hashlib
S = 'https://developer.microsoft.com/json-schemas/fabric/item/report'
TXT, NUM, INT, DATE = 'type text', 'type number', 'Int64.Type', 'type date'
SQL = {TXT: 'string', NUM: 'double', INT: 'int64', DATE: 'dateTime'}
B = {"fontWeight": "bold", "fontSize": "20pt", "color": "#252423"}
H = {"fontWeight": "bold", "fontSize": "12pt", "color": "#252423"}
TXTS = {"fontSize": "11pt", "color": "#252423"}

def g(): return str(uuid.uuid4())
def hx(s): return hashlib.md5(s.encode()).hexdigest()[:20]
def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(txt)
def wj(path, obj): w(path, json.dumps(obj, ensure_ascii=False, indent=2) + '\n')

class Proyecto:
    def __init__(self, out, name, carpeta_datos):
        self.OUT, self.NAME = out, name
        self.SM, self.RP = f'{out}/{name}.SemanticModel', f'{out}/{name}.Report'
        self.carpeta = carpeta_datos; self.tables = []; self.queries = ['CarpetaDatos']; self.M = []; self.rels = []
        self.pages = []; self.no_filtrar = {}
    # ---------- modelo ----------
    @staticmethod
    def col(name, dtype, src, summ='none', fmt=None, hidden=False, sortby=None, calc=False, key=False):
        s = f"\tcolumn '{name}'\n\t\tdataType: {dtype}\n"
        if key: s += '\t\tisKey\n'
        if hidden: s += '\t\tisHidden\n'
        if fmt: s += f'\t\tformatString: {fmt}\n'
        s += f'\t\tlineageTag: {g()}\n\t\tsummarizeBy: {summ}\n'
        if calc: s += '\t\tisNameInferred\n'
        s += f'\t\tsourceColumn: {src}\n'
        if sortby: s += f"\t\tsortByColumn: '{sortby}'\n"
        return s + '\n\t\tannotation SummarizationSetBy = Automatic\n\n'
    def csv_table(self, name, fname, cols, hidden_cols=(), fmts=None, sortby=None, hidden=False):
        fmts = fmts or {}; sortby = sortby or {}
        body = ''.join(self.col(c, SQL[t], c, fmt=fmts.get(c, 'Short Date' if t == DATE else None), hidden=c in hidden_cols, sortby=sortby.get(c)) for c, t in cols)
        tl = ', '.join('{"%s", %s}' % (c, t) for c, t in cols)
        lines = ['let', f'    Origen = Csv.Document(File.Contents(CarpetaDatos & "{fname}"), [Delimiter = ",", Columns = {len(cols)}, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
                 '    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),', f'    Tipos = Table.TransformColumnTypes(Encabezados, {{{tl}}}, "en-US")', 'in', '    Tipos']
        body += f"\tpartition {name} = m\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in lines) + '\n\tannotation PBI_ResultType = Table\n\n'
        w(f'{self.SM}/definition/tables/{name}.tmdl', f"table {name}\n" + ('\tisHidden\n' if hidden else '') + f"\tlineageTag: {g()}\n\n" + body)
        self.tables.append(name); self.queries.append(name)
    def calc_table(self, name, dax, cols, data_category=None):
        body = ''.join(self.col(c, d, f'[{c}]', calc=True, **kw) for c, d, kw in cols)
        body += f"\tpartition {name} = calculated\n\t\tmode: import\n\t\tsource =\n" + ''.join(f'\t\t\t\t{l}\n' for l in dax.split('\n')) + '\n'
        w(f'{self.SM}/definition/tables/{name}.tmdl', f"table {name}\n" + (f'\tdataCategory: {data_category}\n' if data_category else '') + f"\tlineageTag: {g()}\n\n" + body)
        self.tables.append(name)
    def categorias(self, name, campo, filas):
        datos = ', '.join('{ "%s", %d }' % (t, i + 1) for i, t in enumerate(filas))
        self.calc_table(name, f'DATATABLE ( "{campo}", STRING, "Orden", INTEGER, {{ {datos} }} )',
                        [(campo, 'string', {'sortby': 'Orden'}), ('Orden', 'int64', {'hidden': True})])
    def calendario(self, y0, y1):
        dax = f'''VAR Base = CALENDAR ( DATE ( {y0}, 1, 1 ), DATE ( {y1}, 12, 31 ) )
RETURN
    ADDCOLUMNS (
        Base,
        "InicioMes", DATE ( YEAR ( [Date] ), MONTH ( [Date] ), 1 ),
        "Año", YEAR ( [Date] ),
        "MesNum", MONTH ( [Date] )
    )'''
        self.calc_table('Calendario', dax, [('Date', 'dateTime', {'fmt': 'Short Date', 'key': True}), ('InicioMes', 'dateTime', {'fmt': 'mmm yyyy'}),
                                            ('Año', 'int64', {'fmt': '0'}), ('MesNum', 'int64', {'hidden': True})], data_category='Time')
    def m(self, name, folder, fmt, dax, desc=''): self.M.append((name, folder, fmt, dax.strip('\n'), desc))
    def rel(self, a, b, c, d): self.rels.append((a, b, c, d))
    def modelo(self):
        SM = self.SM
        wj(f'{SM}/definition.pbism', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.0", "settings": {}})
        wj(f'{SM}/.platform', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "SemanticModel", "displayName": self.NAME}, "config": {"version": "2.0", "logicalId": g()}})
        w(f'{SM}/definition/database.tmdl', 'database\n\tcompatibilityLevel: 1567\n\n')
        mb = ''
        for name, folder, fmt, dax, desc in self.M:
            if desc: mb += f'\t/// {desc}\n'
            lines = dax.split('\n')
            mb += f"\tmeasure '{name}' = {lines[0]}\n" if len(lines) == 1 else f"\tmeasure '{name}' =\n" + ''.join(f'\t\t\t{l}\n' for l in lines)
            if fmt: mb += f'\t\tformatString: {fmt}\n'
            mb += f'\t\tdisplayFolder: {folder}\n\t\tlineageTag: {g()}\n\n'
        mb += self.col('Columna', 'int64', '[x]', calc=True, hidden=True) + '\tpartition Medidas = calculated\n\t\tmode: import\n\t\tsource = ROW ( "x", 0 )\n\n'
        w(f'{SM}/definition/tables/Medidas.tmdl', f"table Medidas\n\tlineageTag: {g()}\n\n" + mb)
        tables = self.tables + ['Medidas']
        w(f'{SM}/definition/model.tmdl', 'model Model\n\tculture: es-ES\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: es-UY\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n'
          + 'annotation PBI_QueryOrder = ' + json.dumps(self.queries) + '\n\n' + ''.join(f'ref table {t}\n' for t in tables) + '\n')
        w(f'{SM}/definition/expressions.tmdl', f'expression CarpetaDatos = "{self.carpeta}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
          f'\tlineageTag: {g()}\n\n\tannotation PBI_NavigationStepName = Navegación\n\n\tannotation PBI_ResultType = Text\n\n')
        w(f'{SM}/definition/relationships.tmdl', ''.join(f"relationship {g()}\n\tfromColumn: {a}.{b}\n\ttoColumn: {c}.{d}\n\n" for a, b, c, d in self.rels))
    # ---------- informe ----------
    @staticmethod
    def FM(p): return {"Measure": {"Expression": {"SourceRef": {"Entity": "Medidas"}}, "Property": p}}
    @staticmethod
    def FC(t, p): return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": p}}
    @staticmethod
    def L(v): return {"expr": {"Literal": {"Value": v}}}
    def vis(self, page, key, vtype, x, y, wd, ht, roles=None, title=None, sort=None, objects=None, z=0):
        def proj(f):
            f, nombre = f if isinstance(f, tuple) else (f, None)   # (campo, nombre que se lee)
            k = 'Measure' if 'Measure' in f else 'Column'; ent = f[k]['Expression']['SourceRef']['Entity']; p = f[k]['Property']
            r = {"field": f, "queryRef": f"{ent}.{p}", "nativeQueryRef": p}
            return dict(r, displayName=nombre) if nombre else r
        name = hx(page + key); v = {"visualType": vtype}
        if roles:
            v["query"] = {"queryState": {r: {"projections": [proj(f) for f in fs]} for r, fs in roles.items()}}
            if sort: v["query"]["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": True}
        if objects: v["objects"] = objects
        if title: v["visualContainerObjects"] = {"title": [{"properties": {"show": self.L("true"), "text": self.L("'" + title.replace("'", "''") + "'")}}]}
        if vtype != 'textbox': v["drillFilterOtherVisuals"] = True
        wj(f'{self.RP}/definition/pages/{hx(page)}/visuals/{name}/visual.json', {"$schema": f"{S}/definition/visualContainer/2.0.0/schema.json", "name": name,
           "position": {"x": x, "y": y, "z": z, "width": wd, "height": ht, "tabOrder": z}, "visual": v})
        return name
    def anchos(self, ws):
        """Ancho fijo por columna, para que la tabla entre sin barra horizontal."""
        return {"columnHeaders": [{"properties": {"autoSizeColumnWidth": self.L("false")}}],
                "columnWidth": [{"properties": {"value": self.L(f"{an}D")}, "selector": {"metadata": q}} for q, an in ws]}
    def textbox(self, page, key, x, y, wd, ht, runs, z=0):
        paras = [{"textRuns": [{"value": t, "textStyle": st} for t, st in para]} for para in runs]
        return self.vis(page, key, 'textbox', x, y, wd, ht, objects={"general": [{"properties": {"paragraphs": paras}}]}, z=z)
    def titulo(self, page, text): return self.textbox(page, 'titulo', 24, 12, 720, 64, [[(text, B)]])
    def subtitulo(self, page, meas):
        return self.vis(page, 'sub', 'card', 760, 16, 300, 56, roles={"Values": [self.FM(meas)]},
                        objects={"labels": [{"properties": {"fontSize": self.L("10D"), "color": {"solid": {"color": self.L("'#605E5C'")}}}}], "categoryLabels": [{"properties": {"show": self.L("false")}}]})
    def slicer(self, page, field, title, x=1076, y=12, wd=180, ht=64):
        return self.vis(page, 'slicer', 'slicer', x, y, wd, ht, roles={"Values": [field]}, title=title,
                        objects={"data": [{"properties": {"mode": self.L("'Dropdown'")}}], "selection": [{"properties": {"singleSelect": self.L("true")}}]}, z=50)
    def card(self, page, key, x, y, wd, ht, meas, title, z=0, letra=None):
        obj = {"labels": [{"properties": {"fontSize": self.L(f"{letra}D")}}]} if letra else None   # más chica si el valor es un nombre largo
        return self.vis(page, key, 'card', x, y, wd, ht, roles={"Values": [self.FM(meas)]}, title=title, objects=obj, z=z)
    def insight(self, page, x, y, wd, ht, head, paras, z=0):
        return self.textbox(page, 'insight', x, y, wd, ht, [[(head, H)]] + sum([[[(p, TXTS)], [('', TXTS)]] for p in paras], [])[:-1], z=z)
    def page(self, pid, disp): self.pages.append((pid, disp))
    def informe(self, theme):
        RP = self.RP
        wj(f'{RP}/definition.pbir', {"$schema": f"{S}/definitionProperties/1.0.0/schema.json", "version": "4.0", "datasetReference": {"byPath": {"path": f"../{self.NAME}.SemanticModel"}}})
        wj(f'{RP}/.platform', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json", "metadata": {"type": "Report", "displayName": self.NAME}, "config": {"version": "2.0", "logicalId": g()}})
        wj(f'{RP}/definition/version.json', {"$schema": f"{S}/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
        th = json.load(open(theme)); tn = os.path.basename(theme)
        wj(f'{RP}/StaticResources/RegisteredResources/{tn}', th); wj(f'{RP}/StaticResources/SharedResources/BaseThemes/CY24SU06.json', th)
        wj(f'{RP}/definition/report.json', {"$schema": f"{S}/definition/report/2.0.0/schema.json",
            "themeCollection": {"baseTheme": {"name": "CY24SU06", "reportVersionAtImport": "5.55", "type": "SharedResources"}, "customTheme": {"name": tn, "reportVersionAtImport": "5.55", "type": "RegisteredResources"}},
            "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [{"name": "CY24SU06", "path": "BaseThemes/CY24SU06.json", "type": "BaseTheme"}]},
                                 {"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": tn, "path": tn, "type": "CustomTheme"}]}],
            "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True, "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True}})
        for pid, disp in self.pages:
            pg = {"$schema": f"{S}/definition/page/2.0.0/schema.json", "name": hx(pid), "displayName": disp, "displayOption": "FitToPage", "height": 720, "width": 1280}
            if pid in self.no_filtrar:
                src, targets = self.no_filtrar[pid]; pg["visualInteractions"] = [{"source": src, "target": t, "type": "NoFilter"} for t in targets]
            wj(f'{RP}/definition/pages/{hx(pid)}/page.json', pg)
        wj(f'{RP}/definition/pages/pages.json', {"$schema": f"{S}/definition/pagesMetadata/1.0.0/schema.json", "pageOrder": [hx(p) for p, _ in self.pages], "activePageName": hx(self.pages[0][0])})
        wj(f'{self.OUT}/{self.NAME}.pbip', {"$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0", "artifacts": [{"report": {"path": f"{self.NAME}.Report"}}], "settings": {"enableAutoRecovery": True}})
        w(f'{self.OUT}/.gitignore', '**/.pbi/localSettings.json\n**/.pbi/cache.abf\n')
        print('ok', self.NAME, len(self.M), 'medidas,', len(self.pages), 'páginas')

def doc_medidas(p, path, titulo, intro, tablas):
    """Escribe docs/modelo-y-medidas.md con las tablas y el DAX de cada medida, para armar el tablero a mano si hace falta."""
    s = f'# {titulo}\n\n{intro}\n\n## Tablas\n\n| Tabla | Contenido |\n|---|---|\n' + ''.join(f'| `{t}` | {d} |\n' for t, d in tablas)
    if p.rels: s += '\n## Relaciones\n\nTodas de varios a uno, con filtro en una dirección.\n\n' + ''.join(f'- `{a}[{b}]` → `{c}[{d}]`\n' for a, b, c, d in p.rels)
    s += f'\n## Medidas ({len(p.M)})\n\nVan en la tabla `Medidas`. Los nombres tienen que ser exactamente estos, porque unas medidas usan otras.\n'
    carpeta = None
    for name, folder, fmt, dax, desc in p.M:
        if folder != carpeta: s += f'\n### {folder}\n'; carpeta = folder
        s += f'\n**{name}**' + (f' · formato `{fmt}`' if fmt else '') + '\n\n' + (f'{desc}\n\n' if desc else '') + f'```dax\n{name} =\n{dax}\n```\n'
    w(path, s)

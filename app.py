"""
SQL Knowledge Base for Epic Clarity Silver Layer
Databricks App - Plotly Dash

Search, browse, and discover SQL patterns for Epic Clarity reporting tables.
"""

import os
import dash
from dash import html, dcc, callback, Input, Output, State, no_update, ALL
import dash_bootstrap_components as dbc
import pandas as pd
from fuzzywuzzy import fuzz

from data.clarity_kb import CLARITY_TABLES, SQL_PATTERNS, CLINICAL_DOMAINS

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.SLATE, dbc.icons.FONT_AWESOME],
    suppress_callback_exceptions=True,
    title="SQL KB - Epic Clarity Silver",
)

ACCENT = "#00b4d8"
ACCENT_LIGHT = "#90e0ef"
BG_CARD = "#1e293b"
BG_DARK = "#0f172a"

tables_df = pd.DataFrame(CLARITY_TABLES)
patterns_df = pd.DataFrame(SQL_PATTERNS)

# ─── Layout Components ────────────────────────────────────────────────────────

def make_navbar():
    return dbc.Navbar(
        dbc.Container([
            dbc.Row([
                dbc.Col(html.I(className="fa-solid fa-database me-2", style={"color": ACCENT, "fontSize": "1.4rem"})),
                dbc.Col(dbc.NavbarBrand("SQL Knowledge Base", className="fw-bold fs-4")),
                dbc.Col(html.Span("Epic Clarity Silver Layer", className="text-muted ms-2 d-none d-md-inline")),
            ], align="center", className="g-0"),
            dbc.Nav([
                dbc.NavItem(dbc.NavLink("Search", href="/", active="exact", className="px-3")),
                dbc.NavItem(dbc.NavLink("Tables", href="/tables", active="exact", className="px-3")),
                dbc.NavItem(dbc.NavLink("SQL Patterns", href="/patterns", active="exact", className="px-3")),
                dbc.NavItem(dbc.NavLink("Domains", href="/domains", active="exact", className="px-3")),
            ], navbar=True),
        ], fluid=True),
        dark=True,
        color=BG_DARK,
        className="mb-0 border-bottom",
        style={"borderColor": "#334155"},
    )


def make_search_hero():
    return dbc.Container([
        html.Div([
            html.H1("Find the Right SQL", className="display-5 fw-bold text-center mb-2"),
            html.P("Search across Epic Clarity tables, columns, and SQL patterns",
                   className="text-muted text-center mb-4 fs-5"),
            dbc.InputGroup([
                dbc.InputGroupText(html.I(className="fa-solid fa-magnifying-glass"), style={"background": BG_CARD, "borderColor": "#475569", "color": ACCENT}),
                dbc.Input(
                    id="global-search",
                    placeholder="Search tables, columns, SQL patterns, domains...",
                    type="text",
                    style={"background": BG_CARD, "borderColor": "#475569", "color": "#e2e8f0", "fontSize": "1.1rem"},
                    debounce=True,
                ),
            ], size="lg", className="mb-3"),
            html.Div([
                dbc.Badge(d, pill=True, className="me-2 mb-2 cursor-pointer",
                          id={"type": "domain-chip", "index": d},
                          style={"cursor": "pointer", "background": "#334155", "fontSize": "0.85rem"})
                for d in CLINICAL_DOMAINS
            ], className="text-center"),
        ], className="py-5"),
    ], fluid=True, style={"background": f"linear-gradient(180deg, {BG_DARK} 0%, #1a1a2e 100%)"})


def make_stats_bar():
    return dbc.Container([
        dbc.Row([
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(str(len(CLARITY_TABLES)), className="fw-bold mb-0", style={"color": ACCENT}),
                    html.Small("Clarity Tables", className="text-muted"),
                ])
            ], style={"background": BG_CARD, "border": "1px solid #334155"}), md=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(str(len(SQL_PATTERNS)), className="fw-bold mb-0", style={"color": "#f59e0b"}),
                    html.Small("SQL Patterns", className="text-muted"),
                ])
            ], style={"background": BG_CARD, "border": "1px solid #334155"}), md=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(str(len(CLINICAL_DOMAINS)), className="fw-bold mb-0", style={"color": "#10b981"}),
                    html.Small("Clinical Domains", className="text-muted"),
                ])
            ], style={"background": BG_CARD, "border": "1px solid #334155"}), md=3),
            dbc.Col(dbc.Card([
                dbc.CardBody([
                    html.H3(str(sum(len(t.get("key_columns", [])) for t in CLARITY_TABLES)), className="fw-bold mb-0", style={"color": "#8b5cf6"}),
                    html.Small("Documented Columns", className="text-muted"),
                ])
            ], style={"background": BG_CARD, "border": "1px solid #334155"}), md=3),
        ], className="g-3 my-4"),
    ], fluid=True)


def render_table_card(t):
    return dbc.Card([
        dbc.CardHeader([
            html.Div([
                html.Span(t["table"], className="fw-bold fs-5", style={"color": ACCENT}),
                dbc.Badge(t["domain"], className="ms-2", style={"background": "#334155"}),
            ]),
        ], style={"background": BG_DARK, "borderBottom": "1px solid #334155"}),
        dbc.CardBody([
            html.P(t["description"], className="mb-3"),
            dbc.Row([
                dbc.Col([
                    html.Small("Primary Key", className="text-muted d-block"),
                    html.Code(t["primary_key"], style={"color": ACCENT_LIGHT}),
                ], md=4),
                dbc.Col([
                    html.Small("Est. Rows", className="text-muted d-block"),
                    html.Span(t["row_estimate"]),
                ], md=4),
                dbc.Col([
                    html.Small("Update Freq", className="text-muted d-block"),
                    html.Span(t["update_frequency"]),
                ], md=4),
            ], className="mb-3"),
            html.Small("Key Columns", className="text-muted d-block mb-1"),
            html.Div([
                dbc.Badge(c, className="me-1 mb-1", color="secondary", style={"fontFamily": "monospace", "fontSize": "0.8rem"})
                for c in t["key_columns"]
            ], className="mb-3"),
            html.Small("Common Joins", className="text-muted d-block mb-1"),
            html.Div([
                html.Span(j, className="me-3", style={"color": "#94a3b8", "fontSize": "0.85rem"})
                for j in t.get("common_joins", [])
            ], className="mb-2"),
            dbc.Alert(t.get("notes", ""), color="dark", className="mt-2 mb-0", style={"fontSize": "0.85rem", "background": "#0f172a", "border": "1px solid #334155"}),
        ]),
    ], className="mb-3", style={"background": BG_CARD, "border": "1px solid #334155"})


def render_pattern_card(p):
    difficulty_colors = {"Beginner": "#10b981", "Intermediate": "#f59e0b", "Advanced": "#ef4444"}
    return dbc.Card([
        dbc.CardHeader([
            html.Div([
                html.Span(p["title"], className="fw-bold fs-5"),
                dbc.Badge(p["difficulty"], className="ms-2",
                         style={"background": difficulty_colors.get(p["difficulty"], "#64748b")}),
                dbc.Badge(p["domain"], className="ms-2", style={"background": "#334155"}),
            ]),
        ], style={"background": BG_DARK, "borderBottom": "1px solid #334155"}),
        dbc.CardBody([
            html.P(p["description"], className="mb-3"),
            html.Small("Tables Used", className="text-muted d-block mb-1"),
            html.Div([
                dbc.Badge(t, className="me-1 mb-1", style={"fontFamily": "monospace", "background": "#1e3a5f"})
                for t in p["tables_used"]
            ], className="mb-2"),
            html.Div([
                dbc.Badge(tag, pill=True, className="me-1 mb-1", color="secondary", style={"fontSize": "0.75rem"})
                for tag in p.get("tags", [])
            ], className="mb-3"),
            dcc.Markdown(
                f"```sql\n{p['sql']}\n```",
                className="mb-0",
                style={"background": "#0f172a", "borderRadius": "8px", "padding": "1rem", "fontSize": "0.85rem"},
            ),
        ]),
    ], className="mb-3", style={"background": BG_CARD, "border": "1px solid #334155"})


# ─── Page Layouts ─────────────────────────────────────────────────────────────

def page_search():
    return html.Div([
        make_search_hero(),
        make_stats_bar(),
        dbc.Container(id="search-results", fluid=True, className="pb-5"),
    ])


def page_tables():
    return dbc.Container([
        html.H2("Clarity Table Reference", className="mt-4 mb-2 fw-bold"),
        html.P("Complete documentation for Epic Clarity Silver Layer tables", className="text-muted mb-3"),
        dbc.Row([
            dbc.Col([
                dbc.InputGroup([
                    dbc.InputGroupText(html.I(className="fa-solid fa-filter"), style={"background": BG_CARD, "borderColor": "#475569", "color": ACCENT}),
                    dbc.Select(
                        id="table-domain-filter",
                        options=[{"label": "All Domains", "value": "all"}] +
                                [{"label": d, "value": d} for d in CLINICAL_DOMAINS],
                        value="all",
                        style={"background": BG_CARD, "borderColor": "#475569", "color": "#e2e8f0"},
                    ),
                ]),
            ], md=4),
            dbc.Col([
                dbc.Input(
                    id="table-search",
                    placeholder="Filter tables...",
                    style={"background": BG_CARD, "borderColor": "#475569", "color": "#e2e8f0"},
                    debounce=True,
                ),
            ], md=8),
        ], className="mb-4"),
        html.Div(id="tables-list"),
    ], fluid=True, className="py-4")


def page_patterns():
    return dbc.Container([
        html.H2("SQL Pattern Library", className="mt-4 mb-2 fw-bold"),
        html.P("Proven query patterns for Epic Clarity reporting and analytics", className="text-muted mb-3"),
        dbc.Row([
            dbc.Col([
                dbc.Select(
                    id="pattern-domain-filter",
                    options=[{"label": "All Domains", "value": "all"}] +
                            [{"label": d, "value": d} for d in sorted(patterns_df["domain"].unique())],
                    value="all",
                    style={"background": BG_CARD, "borderColor": "#475569", "color": "#e2e8f0"},
                ),
            ], md=3),
            dbc.Col([
                dbc.Select(
                    id="pattern-difficulty-filter",
                    options=[{"label": "All Levels", "value": "all"},
                             {"label": "Beginner", "value": "Beginner"},
                             {"label": "Intermediate", "value": "Intermediate"},
                             {"label": "Advanced", "value": "Advanced"}],
                    value="all",
                    style={"background": BG_CARD, "borderColor": "#475569", "color": "#e2e8f0"},
                ),
            ], md=3),
            dbc.Col([
                dbc.Input(
                    id="pattern-search",
                    placeholder="Search patterns...",
                    style={"background": BG_CARD, "borderColor": "#475569", "color": "#e2e8f0"},
                    debounce=True,
                ),
            ], md=6),
        ], className="mb-4"),
        html.Div(id="patterns-list"),
    ], fluid=True, className="py-4")


def page_domains():
    domain_cards = []
    for domain in CLINICAL_DOMAINS:
        domain_tables = [t for t in CLARITY_TABLES if t["domain"] == domain]
        domain_patterns = [p for p in SQL_PATTERNS if p["domain"] == domain]
        domain_cards.append(
            dbc.Col(
                dbc.Card([
                    dbc.CardBody([
                        html.H5(domain, className="fw-bold mb-2", style={"color": ACCENT}),
                        html.Div([
                            dbc.Badge(f"{len(domain_tables)} tables", className="me-2", color="primary"),
                            dbc.Badge(f"{len(domain_patterns)} patterns", className="me-2", style={"background": "#f59e0b"}),
                        ], className="mb-3"),
                        html.Div([
                            html.Div([
                                html.Code(t["table"], style={"color": ACCENT_LIGHT, "fontSize": "0.85rem"}),
                                html.Span(f" - {t['description'][:60]}...", style={"color": "#94a3b8", "fontSize": "0.8rem"}),
                            ], className="mb-1")
                            for t in domain_tables[:5]
                        ]),
                        html.Div([
                            html.Small(f"+ {len(domain_tables) - 5} more tables", className="text-muted")
                        ] if len(domain_tables) > 5 else []),
                    ]),
                ], style={"background": BG_CARD, "border": "1px solid #334155"}),
                md=4, className="mb-3",
            )
        )

    return dbc.Container([
        html.H2("Clinical Domains", className="mt-4 mb-2 fw-bold"),
        html.P("Browse tables and patterns organized by clinical domain", className="text-muted mb-4"),
        dbc.Row(domain_cards),
    ], fluid=True, className="py-4")


# ─── App Layout ───────────────────────────────────────────────────────────────

app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    make_navbar(),
    html.Div(id="page-content"),
], style={"background": BG_DARK, "minHeight": "100vh", "color": "#e2e8f0"})


# ─── Callbacks ────────────────────────────────────────────────────────────────

@callback(Output("page-content", "children"), Input("url", "pathname"))
def display_page(pathname):
    if pathname == "/tables":
        return page_tables()
    elif pathname == "/patterns":
        return page_patterns()
    elif pathname == "/domains":
        return page_domains()
    return page_search()


@callback(Output("global-search", "value"),
          Input({"type": "domain-chip", "index": ALL}, "n_clicks"),
          prevent_initial_call=True)
def click_domain_chip(n_clicks):
    ctx = dash.callback_context
    if not ctx.triggered:
        return no_update
    trigger = ctx.triggered[0]["prop_id"]
    if "domain-chip" in trigger:
        import json
        idx = json.loads(trigger.split(".")[0])["index"]
        return idx
    return no_update


@callback(Output("search-results", "children"),
          Input("global-search", "value"))
def global_search(query):
    if not query or len(query) < 2:
        return html.Div(
            html.P("Start typing to search across tables, columns, and SQL patterns...",
                   className="text-muted text-center py-5 fs-5"),
        )

    q = query.lower()
    results = []

    matched_tables = []
    for t in CLARITY_TABLES:
        score = 0
        searchable = f"{t['table']} {t['description']} {t['domain']} {' '.join(t.get('key_columns', []))} {' '.join(t.get('common_joins', []))} {t.get('notes', '')}".lower()
        if q in searchable:
            score = 100 if q in t["table"].lower() else 80
        else:
            score = fuzz.partial_ratio(q, searchable)
        if score >= 60:
            matched_tables.append((score, t))

    matched_tables.sort(key=lambda x: x[0], reverse=True)

    matched_patterns = []
    for p in SQL_PATTERNS:
        score = 0
        searchable = f"{p['title']} {p['description']} {p['domain']} {p['sql']} {' '.join(p.get('tags', []))} {' '.join(p.get('tables_used', []))}".lower()
        if q in searchable:
            score = 100 if q in p["title"].lower() else 80
        else:
            score = fuzz.partial_ratio(q, searchable)
        if score >= 60:
            matched_patterns.append((score, p))

    matched_patterns.sort(key=lambda x: x[0], reverse=True)

    if matched_tables:
        results.append(html.H4(f"Tables ({len(matched_tables)} matches)", className="mb-3", style={"color": ACCENT}))
        for _, t in matched_tables[:8]:
            results.append(render_table_card(t))

    if matched_patterns:
        results.append(html.H4(f"SQL Patterns ({len(matched_patterns)} matches)", className="mt-4 mb-3", style={"color": "#f59e0b"}))
        for _, p in matched_patterns[:6]:
            results.append(render_pattern_card(p))

    if not results:
        results.append(html.P(f"No results found for \"{query}\"", className="text-muted text-center py-5 fs-5"))

    return html.Div(results)


@callback(Output("tables-list", "children"),
          Input("table-domain-filter", "value"),
          Input("table-search", "value"))
def filter_tables(domain, search):
    filtered = CLARITY_TABLES
    if domain and domain != "all":
        filtered = [t for t in filtered if t["domain"] == domain]
    if search and len(search) >= 2:
        q = search.lower()
        filtered = [t for t in filtered if q in f"{t['table']} {t['description']} {' '.join(t.get('key_columns',[]))}".lower()]
    return html.Div([render_table_card(t) for t in filtered])


@callback(Output("patterns-list", "children"),
          Input("pattern-domain-filter", "value"),
          Input("pattern-difficulty-filter", "value"),
          Input("pattern-search", "value"))
def filter_patterns(domain, difficulty, search):
    filtered = SQL_PATTERNS
    if domain and domain != "all":
        filtered = [p for p in filtered if p["domain"] == domain]
    if difficulty and difficulty != "all":
        filtered = [p for p in filtered if p["difficulty"] == difficulty]
    if search and len(search) >= 2:
        q = search.lower()
        filtered = [p for p in filtered if q in f"{p['title']} {p['description']} {p['sql']} {' '.join(p.get('tags',[]))}".lower()]
    return html.Div([render_pattern_card(p) for p in filtered])


if __name__ == "__main__":
    port = int(os.getenv("DATABRICKS_APP_PORT", 8050))
    app.run(host="0.0.0.0", port=port, debug=False)

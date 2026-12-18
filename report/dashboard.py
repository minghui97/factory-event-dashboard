"""Read-only explorer for the Udacity synthetic employee event database."""
import os
import secrets
from threading import Lock

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd
from fasthtml.common import (
    A, Div, FastHTML, H1, H2, P, Span, Strong, Style, Title, serve,
)
from starlette.responses import HTMLResponse

from employee_events import QueryBase, Employee, Team
from utils import load_model, project_root
from base_components import Dropdown, BaseComponent, Radio, MatplotlibViz, DataTable
from combined_components import FormGroup, CombinedComponent


class ReportDropdown(Dropdown):
    def build_component(self, entity_id, model):
        self.label = model.name
        return super().build_component(str(entity_id), model)

    def component_data(self, entity_id, model):
        return model.names()

    def outer_div(self, child):
        child.id = self.id + "-choice"
        child.aria_label = f"Select {self.label}"
        return child


class Header(BaseComponent):
    def build_component(self, entity_id, model):
        return Div(P("FACTORY  /  PEOPLE ANALYTICS", cls="eyebrow"),
                   H1(f"{model.name.title()} Performance"),
                   P("Synthetic classroom data   ·   Oct 2023 – Oct 2024", cls="sub"))


def growth(model, entity_id):
    days = model.event_counts(entity_id).fillna(0).set_index("event_date").sort_index()
    totals = days.cumsum()
    totals.columns = ["Positive", "Negative"]
    totals.index = pd.to_datetime(totals.index)
    return totals


class LineChart(MatplotlibViz):
    def visualization(self, entity_id, model):
        counts = growth(model, entity_id)
        fig, ax = plt.subplots(figsize=(7.3, 3.7), layout="constrained")
        counts.plot(ax=ax, color=["#006c69", "#bf5127"], legend=False, x_compat=True)
        self.set_axis_styling(ax, bordercolor="black", fontcolor="black")
        for line, style in zip(ax.lines, ["-", "--"]):
            line.set_linestyle(style)
            line.set_linewidth(2.4)
        ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
        ax.set(title="Cumulative performance events", xlabel="Recorded date", ylabel="Events")
        ax.legend(frameon=False)
        ax.grid(axis="y", alpha=.2)


class BarChart(MatplotlibViz):
    predictor = load_model()

    @classmethod
    def probabilities(cls, entity_id, model):
        features = model.model_data(entity_id)
        return cls.predictor.predict_proba(features)[:, 1:2]

    def visualization(self, entity_id, model):
        scores = self.probabilities(entity_id, model)
        pred = scores.mean() if model.name == "team" else scores[0, 0]
        fig, ax = plt.subplots(figsize=(5.7, 3.7), layout="constrained")
        ax.barh([''], [pred])
        ax.set_xlim(0, 1)
        ax.set_title('Predicted Recruitment Risk', fontsize=20)
        self.set_axis_styling(ax, bordercolor="black", fontcolor="black")
        ax.set_ylim(-1.8, 1.8)
        ax.patches[0].set_color(plt.cm.viridis(.12 + .54 * pred))
        ax.set_xlabel("Probability of class 1")
        ax.text(0, .72, f"{pred:.2%}", fontsize=24, weight="bold")
        detail = f"Mean across {len(scores)} employees" if model.name == "team" else "Individual model score"
        ax.text(0, -.98, detail, fontsize=12)


class Visualizations(CombinedComponent):
    children = [LineChart(), BarChart()]
    outer_div_type = Div(cls='grid')


class NotesTable(DataTable):
    def component_data(self, entity_id, model):
        return model.notes(entity_id).rename(columns={"note_date": "Recorded", "note": "Manager note"})

    def outer_div(self, component):
        return Div(H2("Manager notes"), component, cls="notes")


class DashboardFilters(FormGroup):
    id = "top-filters"
    action = "/update_data"
    method = "POST"
    button_label = "View report"
    children = [
        Radio(values=["Employee", "Team"], name="profile_type",
              hx_get="/update_dropdown", hx_target="#selector"),
        ReportDropdown(id="selector", name="user-selection")
    ]

    def call_children(self, userid, model):
        radio, menu, button = super().call_children(userid, model)
        return [radio, Div(menu, id="selector"), button]


class Summary(BaseComponent):
    def build_component(self, entity_id, model):
        name = model.username(entity_id)[0][0]
        totals = growth(model, entity_id).iloc[-1]
        return Div(Strong(f"{name} · ID {entity_id}"),
                   Span(f"Positive  {totals.Positive:,}", cls="positive"),
                   Span(f"Negative  {totals.Negative:,}", cls="negative"), cls="summary")


class Report(CombinedComponent):
    children = [Header(), DashboardFilters(), Summary(), Visualizations(),
                P("The synthetic data includes negative counts. Scores describe this exercise only.",
                  cls="warning"), NotesTable()]


app = FastHTML(hdrs=(Title("Factory | Event explorer"),
                      Style((project_root / "assets/report.css").read_text())),
               surreal=False, secret_key=secrets.token_urlsafe())
report = Report()
# Matplotlib uses global pyplot state. Serialize rendering.
render_lock = Lock()


def render(entity_id, model: QueryBase):
    if entity_id not in {str(i) for _, i in model.names()}:
        return HTMLResponse('<h1>Profile unavailable</h1><a href="/">Return to employee 1</a>', status_code=404)
    with render_lock:
        return report(entity_id, model)


@app.get("/")
def index():
    return render("1", Employee())


@app.get("/employee/{id}")
def employee(id: str):
    return render(id, Employee())


@app.get("/team/{id}")
def team(id: str):
    return render(id, Team())


# Accept the exact path sent by the starter radio control.
@app.get("/update_dropdown")
@app.get('/update_dropdown{r}')
def update_dropdown(r):
    dropdown = DashboardFilters.children[1]
    print('PARAM', r.query_params['profile_type'])
    if r.query_params['profile_type'] == 'Team':
        return dropdown(None, Team())
    elif r.query_params['profile_type'] == 'Employee':
        return dropdown(None, Employee())


@app.post('/update_data')
async def update_data(r):
    from fasthtml.common import RedirectResponse
    data = await r.form()
    profile_type = data._dict['profile_type']
    id = data._dict['user-selection']
    if profile_type == 'Employee':
        return RedirectResponse(f"/employee/{id}", status_code=303)
    elif profile_type == 'Team':
        return RedirectResponse(f"/team/{id}", status_code=303)

if __name__ == "__main__":
    serve(host="127.0.0.1", port=int(os.getenv("PORT", "57635")), reload=False)

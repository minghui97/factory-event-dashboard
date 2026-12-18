from contextlib import closing
from hashlib import sha256
from pathlib import Path
from sqlite3 import connect

import pytest
from bs4 import BeautifulSoup
from starlette.testclient import TestClient
from employee_events import Employee, Team, QueryBase, QueryMixin, sql_execution

import dashboard

project_root = Path(__file__).resolve().parents[1]


@pytest.fixture
def db_path():
    return project_root / "python-package" / "employee_events" / "employee_events.db"


@pytest.fixture
def db_conn(db_path):
    with closing(connect(db_path.as_uri() + "?mode=ro", uri=True)) as db:
        yield db


@pytest.fixture
def table_names(db_conn):
    return [row[0] for row in db_conn.execute("SELECT name FROM sqlite_master WHERE type='table'")]


def test_db_exists(db_path):
    assert db_path.is_file()
    assert sha256(db_path.read_bytes()).digest() == sha256(sql_execution.db_path.read_bytes()).digest()


def test_employee_table_exists(table_names):
    assert "employee" in table_names


def test_team_table_exists(table_names):
    assert "team" in table_names


def test_employee_events_table_exists(table_names):
    assert "employee_events" in table_names


def test_queries():
    assert isinstance(QueryBase(), QueryMixin)
    assert QueryBase().names() == []
    assert len(Employee().names()) == 25
    assert len(Team().names()) == 5
    assert Employee().username(1) == [("Alex Martinez",)]
    assert Team().username(1) == [("Alpha Team",)]
    assert len(Team().notes(1)) == 35
    assert len(Employee().notes(1)) == 5
    assert Team().event_counts(1).shape == (261, 3)
    assert Team().model_data(1).shape == (7, 2)


def test_mean_of_probabilities():
    values = dashboard.BarChart.probabilities(1, Team())
    assert values.shape == (7, 1)
    assert round(values.mean() * 100, 2) == 7.03
    assert dashboard.growth(Team(), 1).iloc[-1].tolist() == [4360, 3279]


def test_selection_and_recovery():
    with TestClient(dashboard.app) as client:
        first = client.get("/")
        assert "Employee Performance" in first.text
        assert "Alex Martinez" in first.text
        choices = client.get("/update_dropdown?profile_type=Team", headers={"HX-Request": "true"})
        assert len(BeautifulSoup(choices.text, "html.parser").select("option")) == 5
        response = client.post("/update_data", data={"profile_type": "Team", "user-selection": "1"})
        assert [r.status_code for r in response.history] == [303]
        assert response.url.path == "/team/1"
        page = BeautifulSoup(response.text, "html.parser")
        assert page.h1.text == "Team Performance"
        assert len(page.select("img[src^='data:image/png']")) == 2
        assert len(page.select("tr")) == 36
        for bad in ("/employee/0", "/team/6", "/employee/non-numeric"):
            error = client.get(bad)
            assert error.status_code == 404 and "<img" not in error.text
        recovered = BeautifulSoup(client.get("/employee/1").text, "html.parser")
        assert recovered.select_one(".positive").get_text(strip=True).split() == ["Positive", "677"]

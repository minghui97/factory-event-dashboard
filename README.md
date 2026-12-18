# Factory event explorer

Select **Employee** or **Team**, choose a profile and press **View report**. The selector changes immediately. The title, cumulative series, model bar and dated notes change together on submission. For Alpha Team the bar should read **7.03%** across seven people.

[![Test installed dashboard](https://github.com/minghui97/factory-event-dashboard/actions/workflows/test.yml/badge.svg)](https://github.com/minghui97/factory-event-dashboard/actions/workflows/test.yml)

## Run locally

Start at the repository root with a clean CPython 3.12 environment. The captured Windows run used 3.12.16. The source distribution under [dist](python-package/dist/) contains the database. The original source tree is available for rebuilding. Install only the provided classroom model from a trusted copy. The page uses the FastHTML default CDN script for HTMX.

```sh
python -m pip install setuptools==75.8.0 wheel==0.45.1
python -m pip install -r requirements.txt
python -m pip check
python -m pytest -q
python report/dashboard.py
```

Open [the local report](http://127.0.0.1:57635/). Set PORT to choose another available loopback port. Stop with Ctrl+C. For development, run `python -m pip install -e .` from python-package. To reproduce CI, run `python setup.py sdist` there before the root installation in a fresh environment. If reusing an environment after a source edit, force reinstall the new tar.gz with `python -m pip install --force-reinstall --no-deps python-package/dist/employee_events-0.0.tar.gz` from the root. Setuptools can warn that the subpackage lacks its own README. The repository instructions are here.

## Read the report

[QueryBase](python-package/employee_events/query_base.py) groups the signed counts by recorded day and fetches notes separately. [Employee](python-package/employee_events/employee.py) supplies one feature pair. [Team](python-package/employee_events/team.py) supplies one pair per member. The [dashboard](report/dashboard.py) sums daily counts over time and averages individual class-1 probabilities for a team. The bar uses a fixed 0–1 scale and an exact percentage label rounded to two decimals. A missing profile returns 404 with a recovery link. [Tests](tests/test_employee_events.py) include a seven-member aggregation check.

The starter created fictional employees, dated events and notes, and provided the fitted logistic model. Some event values are negative. Keep them for parity with the supplied model. No observed recruitment outcomes are present for independent validation. This classroom exercise supports no employment decisions. Run the server locally and use the results for educational purposes only.

## Credits

Built for the Udacity Data Scientist dashboard project with assistance from OpenAI Codex. The [Udacity starter](https://github.com/udacity/dsnd-dashboard-project/tree/0f6de772d3af8da6c9332debada6f5aff23871b2) supplies the fictional SQLite dataset, model, component interfaces and required controller logic. The [original license](LICENSE.txt) applies to Udacity material. The data and model are unchanged. This noncommercial coursework adds the installed query package, aggregation logic, interactive report, styling, tests and build workflow.

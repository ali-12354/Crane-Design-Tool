## Tools used

- ChatGPT/Codex (GPT-6): inspected the Flask app, traced the editor state, updated the new-design workflow, reviewed the pytest import error, compared the app with the assignment text, and drafted this log.

## Key prompts

1. Asked to analyze the app because after saving a design the button changed to "Update design," but there was no way to close it and start another design without restarting. This led to adding a New design action that resets the form, drawing preview, and edit state.
2. Reported that `pytest -v` failed while importing `tests/conftest.py` with `ModuleNotFoundError: No module named 'app'`. This led to adding `pytest.ini` with `pythonpath = .` and investigating the Python executable used by the bundled environment.
3. Asked to check the app against the assignment, write this log, and record the prompts, tools, and an AI mistake. 

## One AI mistake I caught

After saving a design, the app changed the submit button to "Update design" and kept the saved design selected. There was no in-app way to close that design and start another; restarting cleared the state. I reported this workflow gap. The correction adds a "New design" button that restores the form defaults, clears the drawing preview and selected design ID, and changes the submit button to "Save design."
and there is also no button to delete design so I also tell that and added delete button to delete unwanted design.

## Assignment comparison and verification

- The five minimum app requirements are represented in the code: Flask API routes, server-side validation, SQLite persistence with list/open/update endpoints, SVG drawings with labelled dimensions, and local setup instructions in README.md.
- The README and generated drawing describe the SVG as conceptual, identify component proportions as illustrative estimates, and do not claim structural calculations or certification. The dimensions for span and lifting height come from user inputs; the displayed millimetre values are converted from metres by multiplying by 1000.
- `pytest.ini` was added with `pythonpath = .` to help pytest import the project package. The user-reported `pytest -v` collection error was not reproduced successfully in this environment.
- Submission checklist: this AI_LOG is populated for this session. DECISIONS.md must be written by the user without AI, as required by the assignment.


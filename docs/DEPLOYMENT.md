# Deploy and capture screenshots

Push the contents of the project directory to a GitHub repository. In Render create a Python Web Service from the repository (or use the included render.yaml Blueprint). Select Free, build command `python -m compileall -q .`, start command `python hosted.py`, health check `/health`. The server binds to 0.0.0.0 and PORT. No secrets are needed. The public demo is read-only, uses temporary storage, and rebuilds two recorded runs on startup. It does not stream a new run for every visitor. Free instances can sleep. This is not production hosting.

## Screenshots

Browser navigation was blocked in the build environment, so capture genuine screenshots locally rather than using mockups. Open the hosted demo, select run 2, and use the browser or Windows Snipping Tool to save the dashboard in both themes and the equipment viewer. Save as `docs/images/dashboard-dark.png`, `docs/images/dashboard-light.png`, and `docs/images/equipment.png`. Replace the HTML comment in README with:

```markdown
![Operations dashboard — dark mode](docs/images/dashboard-dark.png)
![Operations dashboard — light mode](docs/images/dashboard-light.png)
![3D equipment library](docs/images/equipment.png)
```

Add the actual Render URL to the README after deployment succeeds.

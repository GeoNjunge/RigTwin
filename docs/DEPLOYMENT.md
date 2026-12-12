# Deploy and capture screenshots

Push the contents of the project directory to a GitHub repository. In Render create a Python Web Service from the repository (or use the included render.yaml Blueprint). Select Free, build command `python -m compileall -q .`, start command `python hosted.py`, health check `/health`. The server binds to 0.0.0.0 and PORT. No secrets are needed. The public demo is read-only, uses temporary storage, and rebuilds two recorded runs on startup. It does not stream a new run for every visitor. Free instances can sleep. This is not production hosting.


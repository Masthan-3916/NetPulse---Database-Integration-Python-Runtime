# NetPulse

NetPulse is a FastAPI device-monitoring API backed by SQLite through SQLAlchemy. Start it from the project root with:

```bash
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to explore the API. The default database is `netpulse.db` in the current working directory; it is intentionally ignored by Git.

Uvicorn is the ASGI server and FastAPI is the ASGI application. ASGI supports asynchronous endpoints such as the simulated probe. This small lab uses synchronous SQLAlchemy sessions; database-backed handlers are synchronous so FastAPI can run them in its worker pool. The probe endpoint is async but performs a brief synchronous lookup, which is a small-lab trade-off. Older WSGI interfaces are synchronous and do not provide ASGI's native async request handling.

Run the test suite with `python -m pytest -q`. Tests use temporary SQLite files. Run `python -m examples.sqlite_crud_demo` to see Create, Read, Update, and Delete using a separate temporary database; the application does not expose a public delete endpoint.
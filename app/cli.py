"""
CLI entry point — allows running the app with `medreport-ai` after pip install.
"""
import uvicorn


def run():
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    run()

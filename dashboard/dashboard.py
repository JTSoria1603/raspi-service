import sys

from app.config import DASHBOARD_HOST, DASHBOARD_PORT


def main():
    try:
        import uvicorn
    except ImportError:
        print(
            "Missing dependency: uvicorn. Install requirements with:\n"
            "  /home/tomy/.pyenv/versions/touchscreen/bin/python -m pip install -r requirements.txt",
            file=sys.stderr,
        )
        raise

    uvicorn.run("app.main:app", host=DASHBOARD_HOST, port=DASHBOARD_PORT)


if __name__ == "__main__":
    main()

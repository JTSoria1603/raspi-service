import sys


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

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()

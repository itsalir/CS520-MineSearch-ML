import sys
import tkinter


if __name__ == "__main__":
    try:
        from minesweeper.run import main
    except ModuleNotFoundError as exc:
        if exc.name == "_tkinter":
            print("Tkinter is not available in your current Python environment.")
            print("Use a Python build with Tk support, for example:")
            print("  /usr/local/bin/python3 run.py")
            print("  /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 run.py")
            print("")
            print("Current interpreter:")
            print(f"  {sys.executable}")
            raise SystemExit(1) from exc
        raise

    try:
        main()
    except tkinter.TclError as exc:
        print("Tkinter started but could not create a visible window.")
        print("Try this command directly in your local terminal:")
        print("  /usr/local/bin/python3 run.py")
        print(f"TclError: {exc}")
        raise SystemExit(1) from exc

from flask import Flask, render_template, redirect, request, make_response
from json import loads, dumps
from db import databases
from uuid import uuid4
from bingx_api import BingXAPI
from functools import wraps
from math import isnan
from threading import Lock
from chatgpt import ChatGPT

app = Flask(__name__, template_folder="site/templates", static_folder="site/static")
all_symbols: list[str] | None = None
lock = Lock()
gpt = ChatGPT()


def is_logined(user_request: request):
    def inner(func):
        @wraps(func)
        def wrapper(*args, **kwargs) -> None:
            user_id = user_request.cookies.get("userid")

            if user_id is None:
                return func(False, *args, **kwargs)

            user_id, session_id = int(user_id), user_request.cookies.get("sessionid")

            if session_id is not None:
                lock.acquire(True)

                does_session_match_user = False
                try:
                    does_session_match_user = databases.sessions.user_session_matches_session_in_db(user_id, session_id)
                except Exception as e:
                    print(e)

                lock.release()

                if does_session_match_user:
                    return func(True, *args, **kwargs)

            return func(False, *args, **kwargs)

        return wrapper

    return inner

@app.get("/about")
def about_us():
    return render_template("about.html")


@app.get("/tutorial")
def tutorial():
    return render_template("tutorial.html")


@app.post("/ask")
def ask_chatgpt():
    chat = request.json
    return gpt.ask(chat)


@app.get("/chatbot")
def chatbot():
    return render_template("chat.html")


@app.post("/change_secrets")
@is_logined(request)
def change_secrets(is_authorized: bool):
    if not is_authorized:
        return "Error", 500

    json = request.json
    user_id = int(request.cookies["userid"])

    lock.acquire(True)

    try:
        databases.notebooks.change_user_secrets(user_id, json["api"], json["secret"])
    except Exception as e:
        print(e)

    lock.release()

    return "OK", 200


@app.post("/change_password")
@is_logined(request)
def change_password(is_authorized: bool):
    if not is_authorized:
        return "Not authorized", 500

    json = request.json
    user_id = int(request.cookies["userid"])

    lock.acquire(True)

    try:
        login = databases.users.get_login_by_user_id(user_id)
        does_old_password_match_old_password_in_db = databases.users.is_password_matches_password_in_db(login,
                                                                                                        json["old"])
    except Exception as e:
        lock.release()
        print(e)
        return "Error", 500

    if lock.locked():
        lock.release()

    if not does_old_password_match_old_password_in_db:
        return "Error", 500

    databases.users.change_password(login, json["new"])

    return "OK", 200


@app.get("/settings")
@is_logined(request)
def settings(is_authorized: bool):
    if not is_authorized:
        return redirect("/")

    lock.acquire(True)

    try:
        login = databases.users.get_login_by_user_id(request.cookies["userid"])
    except Exception as e:
        print(e)

        if login is None:
            login = "UNDEFINED USER"

    lock.release()

    return render_template("settings.html", user_name=login)


@app.get("/")
@app.get("/index.html")
@is_logined(request)
def index(is_authorized: bool):
    if is_authorized:
        return redirect("/notebook")

    return render_template("index.html")


@app.post("/check_user_credentials")
@is_logined(request)
def check_user_credentials(_):
    user_credentials = loads(request.data.decode("utf-8"))
    login, password = user_credentials["login"], user_credentials["passwordHash"]

    lock.acquire(True)
    try:
        if (login and password and databases.users.is_user_in_db(login) and
                databases.users.is_password_matches_password_in_db(login, password)):
            session_id = uuid4().hex
            user_id = databases.users.get_user_id_by_login(login)

            response = make_response("OK")
            response.set_cookie("sessionid", session_id)
            response.set_cookie("userid", str(user_id))

            databases.sessions.set_session(user_id, session_id)

            lock.release()
            return response
    except Exception as e:
        print(e)

    if lock.locked():
        lock.release()

    return "Error", 500


@app.get("/log_out")
@is_logined(request)
def logout(_):
    user_id = request.cookies.get("userid")

    if user_id:
        lock.acquire(True)

        try:
            databases.sessions.drop_session(int(user_id))
        except Exception as e:
            print(e)

        lock.release()

    return redirect("/")


@app.post("/add_user")
@is_logined(request)
def sign_in_user(is_authorized: bool):
    if is_authorized:
        return "Log out please", 500

    user_credentials = loads(request.data.decode("utf-8"))
    login, password = user_credentials["login"], user_credentials["passwordHash"]

    lock.acquire(True)

    try:
        if login and password and not databases.users.is_user_in_db(login):
            databases.users.add_user(login, password)

            lock.release()
            return "OK"
    except Exception as e:
        print(e)

    if lock.locked():
        lock.release()

    return "User already has notebook", 500


@app.get("/register")
@is_logined(request)
def register(is_authorized: bool):
    if is_authorized:
        return redirect("/")

    return render_template("register.html")


@app.get("/notebook")
@is_logined(request)
def notebook(is_authorized: bool):
    global all_symbols

    if is_authorized:
        note_id = request.args.get("note")
        user_id = int(request.cookies["userid"])

        if note_id:
            note_id = int(note_id)

            if note_id == -1:
                note_id = databases.notes.get_last_note_id() + 1
                return redirect(f"/notebook?note={note_id}")

            if databases.notebooks.get_user_secrets(user_id) == ('', ''):
                return redirect("/settings")

            all_symbols = BingXAPI(*databases.notebooks.get_user_secrets(user_id)).get_all_symbols()

            paints = {}

            lock.acquire(True)
            try:
                for canvas_id in range(1, databases.canvases.get_length_of_note(user_id, note_id) + 1):
                    content = databases.canvases.get_user_content_by_note_id(user_id, note_id, canvas_id)

                    paints[canvas_id] = {"json": content[3], "description": content[2], "is_deleted": content[-1]}

                note = databases.notes.get_note(user_id, note_id)

                if note:
                    title, order, is_note_deleted = note[2:5]
                    order = list(map(int, order.strip('][').split(',')))
                else:
                    title, order, is_note_deleted = "TITLE", [1], 0
                    paints[1] = {"json": {}, "description": "Your Description", "is_deleted": 0}

            except Exception as e:
                print(e)

            lock.release()

            return render_template("note.html", paints=paints,
                                   note_id=note_id, title=title, order=order, is_note_deleted=is_note_deleted)

        try:
            notes = databases.notes.get_all_user_notes(user_id)
            notes = {index: note_data for index, note_data in enumerate(notes, 1)}
        except Exception as e:
            print(e)

        return render_template("notebook.html", notes=notes)

    return redirect("/")


@app.get("/charts")
@is_logined(request)
def display_charts(is_authorized: bool):
    if is_authorized:
        return render_template("charts.html")

    return redirect("/")


@app.post("/load_chart")
@is_logined(request)
def load_chart(is_authorized: bool):
    if not is_authorized:
        return "ERROR", 500

    json = request.json

    symbol = json.get("symbol")
    user_id = int(request.cookies["userid"])
    timeframe = json.get("timeframe")
    klines_amount = json.get("klines")
    start_timestamp = json.get("start")
    end_timestamp = json.get("end")

    if symbol and timeframe:
        lock.acquire(True)
        try:
            if not isnan(klines_amount):
                klines = BingXAPI(*databases.notebooks.get_user_secrets(user_id)).get_klines(symbol,
                                                                                             timeframe,
                                                                                             klines_amount)
            else:
                klines = BingXAPI(*databases.notebooks.get_user_secrets(user_id)).get_klines(symbol, timeframe,
                                                                                             start=start_timestamp,
                                                                                             end=end_timestamp)
        except Exception as e:
            print(e)

        lock.release()

        return {
            "open": tuple(klines.open),
            "low": tuple(klines.low),
            "high": tuple(klines.high),
            "close": tuple(klines.close),
            "date": [index.strftime('%Y-%m-%d %H:%M:%S.%f') for index in klines.index.to_list()]
        }

    return {}


@app.post("/save_canvas")
@is_logined(request)
def save_canvas(is_authorized: bool):
    if not is_authorized:
        return "Not Authorized", 401

    json = request.json
    user_id = int(request.cookies["userid"])

    lock.acquire(True)

    try:
        databases.canvases.save_canvas(user_id, json["noteId"], json["canvasId"], dumps(json))
    except Exception as e:
        print(e)

    lock.release()

    return "OK"


@app.post("/save_content")
@is_logined(request)
def save_content(is_authorized: bool):
    if not is_authorized:
        return "Not Authorized", 401

    json = request.json
    user_id = int(request.cookies["userid"])

    lock.acquire(True)

    try:
        databases.canvases.save_content(user_id, json["noteId"], json["canvasId"], json["description"],
                                        json["is_deleted"])
    except Exception as e:
        print(e)

    lock.release()

    return "OK"


@app.post("/save_note")
@is_logined(request)
def save_note(is_authorized: bool):
    if not is_authorized:
        return "Not Authorized", 401

    json = request.json

    note_id = json["noteid"]
    title = json["title"]
    is_deleted = json["is_deleted"]
    order = json["order"]
    user_id = int(request.cookies["userid"])

    lock.acquire(True)

    try:
        databases.notes.save_note(user_id, note_id, title, order, is_deleted)
    except Exception as e:
        print(e)
        lock.release()
        return "Error", 500

    lock.release()

    return "OK"


@app.get("/39408340340484083404380348043.0487047434074043/")
@is_logined(request)
def paint(is_authorized: bool):
    if is_authorized:
        paint_id = int(request.args["paintid"])
        note_id = int(request.args["noteid"])

        lock.acquire(True)
        try:
            canvas_json = databases.canvases.get_user_content_by_note_id(
                request.cookies["userid"], note_id, paint_id)

            if not canvas_json:
                canvas_json = '{"data": {"version": "5.3.0", "objects": []}, "canvasId": 4, "noteId": 1, "zoom": 1,' + \
                               '"pan": {"x": 0, "y": 0}}'
            else:
                canvas_json = canvas_json[3]
        except Exception as e:
            print(e)

        lock.release()

        return render_template("paint.html", timeframes=("1m", "3m", "5m", "15m", "30m",
                                                         "1h", "2h", "4h", "6h", "8h", "12h", "1d", "3d",
                                                         "1w", "1M"),
                               symbols=all_symbols, paint_id=paint_id, note_id=note_id, canvas=canvas_json)

    return redirect("/")


@app.post("/get_candles")
@is_logined(request)
def send_candles_to_site(_):
    json = request.json

    user_id = int(request.cookies["userid"])
    symbol = json.get("symbol")
    timeframe = json.get("timeframe")
    if symbol is not None and timeframe is not None:
        klines = BingXAPI(*databases.notebooks.get_user_secrets(user_id)).get_klines(symbol, timeframe, 1000)

        return {
            "open": tuple(klines.open),
            "low": tuple(klines.low),
            "high": tuple(klines.high),
            "close": tuple(klines.close),
            "date": [index.strftime('%Y-%m-%d %H:%M:%S.%f') for index in klines.index.to_list()]
        }

    return {}


if __name__ == '__main__':
    app.run(debug=True)

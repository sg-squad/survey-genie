import http.client
import os
import subprocess
import sys
import time

import pytest
from playwright.sync_api import sync_playwright

BASE_URL = "http://127.0.0.1:8000"
HTTP_OK = 200


def wait_for_server(timeout: float = 15.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        connection = http.client.HTTPConnection("127.0.0.1", 8000, timeout=1)
        try:
            connection.request("GET", "/")
            response = connection.getresponse()
            if response.status == HTTP_OK:
                return
        except (ConnectionError, TimeoutError, http.client.HTTPException):
            time.sleep(0.25)
        finally:
            connection.close()

    msg = f"Timed out waiting for Flask app at {BASE_URL}"
    raise RuntimeError(msg)


@pytest.fixture(scope="session")
def live_server():
    env = os.environ.copy()
    env["FLASK_APP"] = "survey_genie"
    process = subprocess.Popen(  # noqa: S603
        [
            sys.executable,
            "-m",
            "flask",
            "--app",
            "survey_genie",
            "run",
            "--no-debugger",
            "--no-reload",
            "-p",
            "8000",
        ],
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    try:
        wait_for_server()
        yield BASE_URL
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture()
def page(browser, live_server):
    context = browser.new_context(base_url=live_server)
    page = context.new_page()
    yield page
    context.close()

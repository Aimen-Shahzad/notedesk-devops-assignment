import os
import socket
from urllib.parse import urlsplit
from uuid import uuid4

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By


@pytest.fixture
def browser():
    base_url = urlsplit(os.environ.get("BASE_URL", "http://app:8000"))
    if base_url.scheme == "http" and base_url.hostname == "app":
        address = socket.gethostbyname("app")
        base_url = base_url._replace(netloc=f"{address}:{base_url.port or 80}")

    options = Options()
    options.binary_location = "/usr/bin/chromium"
    options.page_load_strategy = "eager"
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--no-proxy-server")
    options.add_argument("--window-size=1200,850")

    with webdriver.Chrome(
        service=Service("/usr/bin/chromedriver"), options=options
    ) as driver:
        driver.implicitly_wait(5)
        driver.set_page_load_timeout(15)
        driver.get(base_url.geturl())
        yield driver


def submit_note(browser, course, title):
    course_input = browser.find_element(By.ID, "course")
    course_input.clear()
    course_input.send_keys(course)
    browser.find_element(By.ID, "title").send_keys(title)
    browser.find_element(By.ID, "add-note").click()


def find_note_item(browser, title):
    return browser.find_element(
        By.XPATH, f"//li[.//span[@class='note-title' and text()='{title}']]"
    )


def test_add_note_persists_after_reload(browser):
    title = f"Distributed Consensus {uuid4().hex[:8]}"
    submit_note(browser, "CSC336", title)
    item = find_note_item(browser, title)
    assert item.get_attribute("data-status") == "unread"
    assert item.find_element(By.CLASS_NAME, "note-course").text == "CSC336"

    browser.refresh()
    reloaded = find_note_item(browser, title)
    assert reloaded.find_element(By.CLASS_NAME, "note-status").text == "Reviewed"


def test_mark_note_reviewed_persists_after_reload(browser):
    title = f"Docker Networking {uuid4().hex[:8]}"
    submit_note(browser, "CSC336", title)
    find_note_item(browser, title).find_element(By.TAG_NAME, "button").click()

    browser.refresh()
    reloaded = find_note_item(browser, title)
    assert reloaded.get_attribute("data-status") == "reviewed"
    assert reloaded.find_element(By.CLASS_NAME, "note-status").text == "Reviewed"


def test_multiple_course_notes_persist(browser):
    first = f"CI Pipelines {uuid4().hex[:6]}"
    second = f"JUnit Reports {uuid4().hex[:6]}"
    submit_note(browser, "CSC336", first)
    submit_note(browser, "SWE312", second)

    browser.refresh()
    first_item = find_note_item(browser, first)
    second_item = find_note_item(browser, second)
    assert first_item.find_element(By.CLASS_NAME, "note-course").text == "CSC336"
    assert second_item.find_element(By.CLASS_NAME, "note-course").text == "SWE312"

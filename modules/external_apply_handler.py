'''
Attempts to auto-fill and submit external job application forms (Greenhouse, Lever, Ashby, generic).
'''

import os
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys

from modules.helpers import print_lg, buffer


def _element_key(element) -> str:
    return (
        element.get_attribute("id")
        or element.get_attribute("name")
        or element.get_attribute("data-qa")
        or str(element.location)
    )


def _safe_send(driver, element, value: str) -> bool:
    if value is None:
        return False
    value = str(value)
    try:
        driver.execute_script(
            """
            const el = arguments[0];
            const val = arguments[1];
            el.focus();
            el.value = val;
            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
            """,
            element,
            value,
        )
        current = (element.get_attribute("value") or "").strip()
        if current == value:
            return True
    except Exception:
        pass
    try:
        element.click()
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(Keys.DELETE)
        element.send_keys(value)
        return True
    except Exception:
        try:
            element.clear()
            element.send_keys(value)
            return True
        except Exception:
            return False


def _fill_element(driver, element, value: str, filled_keys: set[str]) -> bool:
    key = _element_key(element)
    if key in filled_keys:
        return False
    if not element.is_displayed():
        return False
    current = (element.get_attribute("value") or "").strip()
    if current == str(value).strip():
        filled_keys.add(key)
        return True
    if _safe_send(driver, element, value):
        filled_keys.add(key)
        return True
    return False


def _fill_by_selectors(driver, selectors: list[str], value: str, filled_keys: set[str]) -> bool:
    if not value:
        return False
    for selector in selectors:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            for el in elements:
                if _fill_element(driver, el, value, filled_keys):
                    return True
        except Exception:
            continue
    return False


def _fill_by_label_keywords(driver, keywords: list[str], value: str, filled_keys: set[str]) -> bool:
    if not value:
        return False
    for keyword in keywords:
        xpath = (
            f"//label[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{keyword}')]"
            f"/following::input[1] | "
            f"//label[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{keyword}')]"
            f"/following::textarea[1]"
        )
        try:
            for el in driver.find_elements(By.XPATH, xpath):
                if _fill_element(driver, el, value, filled_keys):
                    return True
        except Exception:
            continue
    return False


def _upload_resume(driver, resume_path: str) -> bool:
    if not resume_path or not os.path.isfile(resume_path):
        return False
    abs_path = os.path.abspath(resume_path)
    selectors = [
        "input[type='file']",
        "input#resume",
        "input[name='resume']",
        "input[data-qa='file-input']",
        "input[accept*='pdf']",
    ]
    for selector in selectors:
        try:
            for el in driver.find_elements(By.CSS_SELECTOR, selector):
                try:
                    el.send_keys(abs_path)
                    buffer(1)
                    return True
                except Exception:
                    continue
        except Exception:
            continue
    return False


def _click_submit(driver) -> bool:
    submit_xpaths = [
        "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'submit application')]",
        "//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'submit')]",
        "//input[@type='submit']",
        "//button[@type='submit']",
        "//a[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'submit application')]",
    ]
    for xpath in submit_xpaths:
        try:
            for btn in driver.find_elements(By.XPATH, xpath):
                if not btn.is_displayed():
                    continue
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
                buffer(0.5)
                btn.click()
                buffer(2)
                return True
        except Exception:
            continue
    return False


def _click_continue_buttons(driver, max_clicks: int = 5) -> None:
    labels = ["Continue", "Next", "Review", "Apply", "I Agree", "Accept"]
    for _ in range(max_clicks):
        clicked = False
        for label in labels:
            try:
                btn = driver.find_element(By.XPATH, f"//button[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{label.lower()}')]")
                if btn.is_displayed():
                    btn.click()
                    buffer(1)
                    clicked = True
                    break
            except Exception:
                continue
        if not clicked:
            break


def _fill_common_fields(driver, profile: dict) -> int:
    filled = 0
    filled_keys: set[str] = set()
    field_map = [
        (["#first_name", "input[name='first_name']", "input[name='firstName']", "input[id*='first']"], profile["first_name"]),
        (["#last_name", "input[name='last_name']", "input[name='lastName']", "input[id*='last']"], profile["last_name"]),
        (["#email", "input[name='email']", "input[type='email']"], profile["email"]),
        (["#phone", "input[name='phone']", "input[name='mobile']", "input[id*='phone']:not([id*='country'])", "input[id*='mobile']", "input[type='tel']:not([name*='country']):not([id*='country'])"], profile["phone"]),
        (["#location", "input[name='location']", "input[name='city']"], profile["city"]),
        (["input[name='urls[LinkedIn]']", "input[name='linkedin']"], profile["linkedin"]),
        (["input[name*='experience']", "input[id*='experience']"], profile.get("experience", "")),
        (["input[name*='last']", "input[id*='last_working']"], profile.get("last_working_day", "")),
    ]
    for selectors, value in field_map:
        if _fill_by_selectors(driver, selectors, value, filled_keys):
            filled += 1
    if _fill_by_label_keywords(driver, ["first name"], profile["first_name"], filled_keys):
        filled += 1
    if _fill_by_label_keywords(driver, ["last name"], profile["last_name"], filled_keys):
        filled += 1
    if _fill_by_label_keywords(driver, ["email"], profile["email"], filled_keys):
        filled += 1
    if _fill_by_label_keywords(driver, ["phone number", "mobile number", "mobile phone"], profile["phone"], filled_keys):
        filled += 1
    elif _fill_by_label_keywords(driver, ["phone", "mobile"], profile["phone"], filled_keys):
        filled += 1
    skills = profile.get("skills", "")
    if skills:
        for selector in ["textarea[name*='skill']", "textarea[id*='skill']", "textarea"]:
            try:
                for el in driver.find_elements(By.CSS_SELECTOR, selector):
                    if _fill_element(driver, el, skills, filled_keys):
                        filled += 1
                        break
            except Exception:
                continue
    return filled


def try_external_apply(driver, resume_path: str, profile: dict, pause_before_submit: bool = False) -> tuple[bool, str]:
    '''
    Tries to complete an external application form. Returns (submitted, current_url).
    '''
    url = driver.current_url or ""
    print_lg(f"Attempting external auto-apply on: {url}")

    try:
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
    except TimeoutException:
        print_lg("External page did not load in time.")
        return False, url

    buffer(2)
    _click_continue_buttons(driver)

    filled = _fill_common_fields(driver, profile)
    resume_uploaded = _upload_resume(driver, resume_path)
    print_lg(f"External form: filled {filled} fields, resume uploaded: {resume_uploaded}")

    if pause_before_submit:
        print_lg("pause_before_submit is on — review the external form in the browser, then submit manually if needed.")
        return False, url

    submitted = _click_submit(driver)
    if submitted:
        print_lg("External application submit clicked.")
        buffer(2)
        return True, driver.current_url

    print_lg("Could not auto-submit external application (form may need manual steps).")
    return False, url

'''
Author:     Sai Vignesh Golla
LinkedIn:   https://www.linkedin.com/in/saivigneshgolla/

Copyright (C) 2024 Sai Vignesh Golla

License:    GNU Affero General Public License
            https://www.gnu.org/licenses/agpl-3.0.en.html
            
GitHub:     https://github.com/GodsScion/Auto_job_applier_linkedIn

Support me: https://github.com/sponsors/GodsScion

version:    26.01.20.5.08
'''

from modules.helpers import get_default_temp_profile, make_directories
from config.settings import (
    run_in_background, stealth_mode, disable_extensions, safe_mode,
    file_name, failed_file_name, logs_folder_path, generated_resume_path,
    use_existing_chrome, chrome_debugger_port, chrome_profile_directory,
)
from config.questions import default_resume_path

# Always import standard Selenium options; stealth is optional enhancement
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
try:
    import undetected_chromedriver as uc
except Exception:
    uc = None

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from modules.helpers import find_default_profile_directory, critical_error_log, print_lg
from selenium.common.exceptions import SessionNotCreatedException
import json
import os
import re
import shutil
import socket
import subprocess
import time
import urllib.request


def get_chrome_major_version() -> int | None:
    '''
    Detects the installed Google Chrome major version for ChromeDriver matching.
    '''
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for chrome_path in chrome_paths:
        try:
            completed = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 f"(Get-Item '{chrome_path}').VersionInfo.ProductVersion"],
                capture_output=True, text=True, check=False
            )
            version = (completed.stdout or "").strip()
            match = re.match(r"^(\d+)\.", version)
            if match:
                return int(match.group(1))
        except Exception:
            continue
    return None


def get_chrome_executable() -> str | None:
    '''
    Returns the path to chrome.exe if found.
    '''
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for chrome_path in chrome_paths:
        if os.path.exists(chrome_path):
            return chrome_path
    return None


def is_debugger_available(port: int) -> bool:
    '''
    Returns True if Chrome remote debugging is already listening on port.
    '''
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1.5):
            return True
    except OSError:
        return False


def wait_for_debugger(port: int, timeout: float = 45.0) -> bool:
    '''
    Waits until Chrome remote debugging responds on the given port.
    '''
    deadline = time.time() + timeout
    while time.time() < deadline:
        if is_debugger_available(port):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=2) as response:
                    data = json.loads(response.read().decode("utf-8", errors="ignore"))
                    if data.get("webSocketDebuggerUrl") or data.get("Browser"):
                        return True
            except Exception:
                pass
        time.sleep(0.5)
    return False


def chrome_process_running() -> bool:
    '''
    Returns True if any chrome.exe process is still running.
    '''
    try:
        if os.name == "nt":
            result = subprocess.run(["tasklist", "/FI", "IMAGENAME eq chrome.exe"], capture_output=True, text=True, check=False)
            return "chrome.exe" in (result.stdout or "").lower()
        result = subprocess.run(["pgrep", "-f", "Google Chrome"], capture_output=True, check=False)
        return result.returncode == 0
    except Exception:
        return False


def close_running_chrome() -> None:
    '''
    Closes running Chrome processes so profile files can be reused.
    '''
    print_lg("Closing existing Chrome windows...")
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/IM", "chrome.exe", "/T"], capture_output=True, check=False)
        else:
            subprocess.run(["pkill", "-f", "Google Chrome"], capture_output=True, check=False)
        for _ in range(20):
            if not chrome_process_running():
                break
            time.sleep(0.5)
        time.sleep(1.5)
    except Exception as e:
        print_lg("Could not fully close Chrome automatically:", e)


def clear_profile_lock_files(profile_dir: str) -> None:
    '''
    Removes leftover Chrome lock/devtools files that block a new session.
    '''
    lock_names = ["DevToolsActivePort", "SingletonLock", "SingletonCookie", "SingletonSocket", "lockfile"]
    for name in lock_names:
        path = os.path.join(profile_dir, name)
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception:
            pass


def get_bot_profile_root() -> str:
    '''
    Returns a dedicated Chrome user-data dir for the bot.
    '''
    if os.name == "nt":
        root = r"C:\temp\auto-job-apply-chrome"
    else:
        root = os.path.join(os.path.expanduser("~"), ".auto-job-apply-chrome")
    os.makedirs(root, exist_ok=True)
    return root


def apply_stealth_scripts(driver) -> None:
    '''
    Hides common automation signals that trigger LinkedIn's insecure-browser block.
    '''
    try:
        driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
                Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
                window.chrome = window.chrome || { runtime: {} };
                Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
                Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
            """
        })
    except Exception as e:
        print_lg("Could not apply stealth scripts:", e)


def launch_real_chrome(port: int, user_data_dir: str, profile_name: str = "Default", start_url: str = "https://www.linkedin.com/feed/") -> None:
    '''
    Starts a normal chrome.exe (not Chromedriver-launched) using the user's real profile.
    '''
    chrome_exe = get_chrome_executable()
    if not chrome_exe:
        raise FileNotFoundError("Google Chrome executable not found.")

    clear_profile_lock_files(user_data_dir)
    clear_profile_lock_files(os.path.join(user_data_dir, profile_name))

    args = [
        chrome_exe,
        f"--remote-debugging-port={port}",
        "--remote-debugging-address=127.0.0.1",
        f"--user-data-dir={user_data_dir}",
        f"--profile-directory={profile_name}",
        "--no-first-run",
        "--no-default-browser-check",
        "--remote-allow-origins=*",
        "--disable-popup-blocking",
        "--disable-session-crashed-bubble",
        start_url,
    ]
    print_lg(f"Launching your Chrome profile with remote debugging on port {port}...")
    subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not wait_for_debugger(port, timeout=90):
        raise TimeoutError(f"Chrome did not open remote debugging on port {port}. Close Chrome fully and try again.")


def attach_to_existing_chrome(port: int):
    '''
    Attaches Selenium to an already-running normal Chrome instance.
    '''
    print_lg(f"Attaching bot to your existing Chrome on 127.0.0.1:{port} ...")
    options = Options()
    options.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
    options.page_load_strategy = "eager"
    driver = webdriver.Chrome(options=options)
    print_lg(f"Attached successfully. Current page: {driver.current_url}")
    try:
        apply_stealth_scripts(driver)
    except Exception:
        pass
    wait = WebDriverWait(driver, 5)
    actions = ActionChains(driver)
    return options, driver, actions, wait


def create_driver_with_options(options):
    '''
    Creates a Chrome WebDriver for the given options.
    '''
    use_stealth = stealth_mode and uc is not None
    if use_stealth:
        print_lg("Starting undetected Chrome (helps bypass LinkedIn secure-browser checks)...")
        chrome_major = get_chrome_major_version()
        if chrome_major:
            print_lg(f"Using ChromeDriver for Chrome major version {chrome_major}")
            driver = uc.Chrome(options=options, version_main=chrome_major)
        else:
            driver = uc.Chrome(options=options)
    else:
        print_lg("Starting Chrome WebDriver...")
        driver = webdriver.Chrome(options=options)
    apply_stealth_scripts(driver)
    return driver


def build_base_options():
    use_stealth = stealth_mode and uc is not None
    options = uc.ChromeOptions() if use_stealth else Options()
    if run_in_background:
        options.add_argument("--headless=new")
    if disable_extensions:
        options.add_argument("--disable-extensions")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--remote-allow-origins=*")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--disable-blink-features=AutomationControlled")
    if not use_stealth:
        options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        options.add_experimental_option("useAutomationExtension", False)
    return options


def debugger_uses_user_profile(port: int, profile_dir: str) -> bool:
    '''
    Returns True if the Chrome listening on the debugger port is using the user's real profile.
    '''
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name = 'chrome.exe'\" | Select-Object -ExpandProperty CommandLine"],
            capture_output=True, text=True, check=False
        )
        output = (result.stdout or "")
        if f"--remote-debugging-port={port}" not in output and f"--remote-debugging-port={port} " not in output:
            # Some launches put the flag without further matching; still check user-data-dir presence
            pass
        normalized = profile_dir.replace("\\", "/").lower()
        for line in output.splitlines():
            if f"--remote-debugging-port={port}" in line or "--remote-debugging-port=" + str(port) in line:
                line_norm = line.replace("\\", "/").lower()
                if normalized.lower() in line_norm and "auto-job-apply-chrome" not in line_norm:
                    return True
                if "auto-job-apply-chrome" in line_norm:
                    return False
        # Fallback: if debugger is up but command lines don't show user profile, treat as wrong profile
        return False
    except Exception:
        return False


def createChromeSession(isRetry: bool = False):
    make_directories([file_name,failed_file_name,logs_folder_path+"/screenshots",default_resume_path,generated_resume_path+"/temp"])
    profile_dir = find_default_profile_directory()
    profile_name = (chrome_profile_directory or "Default").strip() or "Default"
    port = int(chrome_debugger_port)

    # Use the user's existing/real Chrome profile (keeps LinkedIn login)
    if use_existing_chrome and not isRetry:
        if not profile_dir:
            raise FileNotFoundError("Could not find your Chrome user data directory.")

        if is_debugger_available(port) and debugger_uses_user_profile(port, profile_dir):
            print_lg("Attaching to your existing Chrome browser (logged-in profile)...")
            return attach_to_existing_chrome(port)

        print_lg(f"Opening your real Chrome profile so LinkedIn stays logged in:\n  {profile_dir} [{profile_name}]")
        if chrome_process_running():
            close_running_chrome()
        clear_profile_lock_files(profile_dir)
        clear_profile_lock_files(os.path.join(profile_dir, profile_name))
        launch_real_chrome(port, profile_dir, profile_name, "https://www.linkedin.com/feed/")
        return attach_to_existing_chrome(port)

    # Fallback: Selenium/undetected managed Chrome
    options = build_base_options()
    print_lg("IF YOU HAVE MORE THAN 10 TABS OPENED, PLEASE CLOSE OR BOOKMARK THEM! Or it's highly likely that application will just open browser and not do anything!")
    if isRetry or safe_mode or not profile_dir:
        print_lg("Will login with a guest profile, browsing history will not be saved in the browser!")
        options.add_argument(f"--user-data-dir={get_default_temp_profile()}")
    else:
        options.add_argument(f"--user-data-dir={profile_dir}")
        options.add_argument(f"--profile-directory={profile_name}")

    driver = create_driver_with_options(options)
    try:
        driver.maximize_window()
    except Exception:
        pass
    wait = WebDriverWait(driver, 5)
    actions = ActionChains(driver)
    return options, driver, actions, wait

try:
    options, driver, actions, wait = None, None, None, None
    options, driver, actions, wait = createChromeSession()
except SessionNotCreatedException as e:
    critical_error_log("Failed to create Chrome Session, retrying with guest profile", e)
    options, driver, actions, wait = createChromeSession(True)
except Exception as e:
    msg = 'Could not open Chrome for LinkedIn. Close all Chrome windows and try again.\n\nIf LinkedIn still says the browser is not secure, the bot will open a normal Chrome window — sign in there.'
    if isinstance(e, TimeoutError):
        msg = str(e)
    print_lg(msg)
    critical_error_log("In Opening Chrome", e)
    from pyautogui import alert
    alert(msg, "Error in opening chrome")
    try:
        if driver:
            driver.quit()
    except Exception:
        exit()

# import pytest
# import allure
# from pathlib import Path
# from playwright.sync_api import sync_playwright

# # ========================================================================
# # PYTEST + PLAYWRIGHT TEST CONFIGURATION FILE
# # ========================================================================
# # This file provides:
# # 1. Command-line options (browser, base URL, video, screenshots, etc.)
# # 2. Hooks to track test results
# # 3. Fixtures for browser setup and teardown
# # 4. Screenshot, video, and trace attachments to Allure reports
# # ========================================================================


# # ----------------------------------------------------------------------------
# # STEP 1: ADD COMMAND LINE OPTIONS
# # ----------------------------------------------------------------------------
# def pytest_addoption(parser):
#     """
#     Adds command line options for test configuration.
#     You can override these when running pytest or store defaults in pytest.ini.
#     """
#     parser.addoption("--browser", default="chromium", help="Browser: chromium, firefox, webkit")
#     parser.addoption("--headed", action="store_true", help="Run in headed (visible) mode")
#     parser.addoption("--base-url", default="https://tutorialsninja.com/demo/", help="Base URL for tests")
#     parser.addoption("--video", default="retain-on-failure", help="Record video: on, off, retain-on-failure")
#     parser.addoption("--screenshot", default="only-on-failure", help="Take screenshot: on, off, only-on-failure")
#     parser.addoption("--tracing", default="retain-on-failure", help="Tracing: on, off, retain-on-failure")


# # ----------------------------------------------------------------------------
# # STEP 2: GET CONFIGURATION VALUE (CMDLINE OR pytest.ini)
# # ----------------------------------------------------------------------------
# def get_config_value(config, option_name):
#     """
#     Helper to read configuration values.
#     Tries to get from command line first, otherwise from pytest.ini.
#     Supports both string and boolean options.
#     """
#     # Try command-line first
#     cmd_value = config.getoption(option_name)
#     if cmd_value is not None:
#         return cmd_value

#     # Fallback to pytest.ini
#     if option_name == "headed":
#         ini_value = config.getini(option_name)
#         return ini_value.lower() == "true" if isinstance(ini_value, str) else ini_value
#     else:
#         return config.getini(option_name)


# # ----------------------------------------------------------------------------
# # STEP 3: HOOK TO TRACK TEST RESULTS (PASS/FAIL)
# # ----------------------------------------------------------------------------
# @pytest.hookimpl(hookwrapper=True)
# def pytest_runtest_makereport(item, call):
#     """
#     Captures the test result (pass/fail/skip) after each test.
#     This is used later to decide whether to take screenshots or save traces.
#     """
#     outcome = yield
#     report = outcome.get_result()
#     setattr(item, f"rep_{report.when}", report)


# # ----------------------------------------------------------------------------
# # STEP 4: FIXTURE 1 - BROWSER CONTEXT SETUP
# # ----------------------------------------------------------------------------
# @pytest.fixture(scope="function")
# def browser_context(request):
#     """
#     Creates and manages the Playwright browser context.
#     - Reads configuration (browser, headed mode, video settings)
#     - Starts the Playwright browser
#     - Enables video recording if configured
#     - Cleans up automatically after each test
#     """
#     # Read configuration values
#     browser_name = get_config_value(request.config, "browser")
#     headed_flag = get_config_value(request.config, "headed")
#     video_option = get_config_value(request.config, "video")

#     print(f"[OK] Starting browser: {browser_name}")
#     print(f"[OK] Headless mode: {not headed_flag} (headed={headed_flag})")

#     # Start Playwright
#     playwright = sync_playwright().start()

#     # Launch the specified browser
#     if browser_name.lower() == "chromium":
#         browser = playwright.chromium.launch(headless=not headed_flag)
#     elif browser_name.lower() == "firefox":
#         browser = playwright.firefox.launch(headless=not headed_flag)
#     elif browser_name.lower() == "webkit":
#         browser = playwright.webkit.launch(headless=not headed_flag)
#     else:
#         raise ValueError(f"[FAIL] Unsupported browser: {browser_name}")

#     # Create a browser context (optionally with video recording)
#     if video_option in ["on", "retain-on-failure"]:
#         context = browser.new_context(record_video_dir="reports/videos")
#     else:
#         context = browser.new_context()

#     # Yield the context for use in tests
#     yield context

#     # Clean up after the test
#     print("[CLEANUP] Closing browser context and stopping Playwright...")
#     context.close()
#     browser.close()
#     playwright.stop()


# # ----------------------------------------------------------------------------
# # STEP 5: FIXTURE 2 - PAGE CREATION AND TEST ARTIFACT MANAGEMENT
# # ----------------------------------------------------------------------------
# @pytest.fixture(scope="function")
# def page(request, browser_context):
#     """
#     Creates a new browser page for each test.
#     - Navigates to the base URL
#     - Starts tracing (if enabled)
#     - Captures screenshots, traces, and videos for failed tests
#     - Attaches all artifacts to Allure report
#     """
#     # Read test configuration
#     base_url = get_config_value(request.config, "base_url")
#     screenshot_option = get_config_value(request.config, "screenshot")
#     tracing_option = get_config_value(request.config, "tracing")
#     video_option = get_config_value(request.config, "video")

#     print(f"[INFO] Navigating to: {base_url}")

#     # Start tracing if enabled
#     if tracing_option in ["on", "retain-on-failure"]:
#         print("[TRACE] Tracing enabled - capturing screenshots and actions")
#         browser_context.tracing.start(screenshots=True, snapshots=True, sources=True)

#     # Create and navigate to base URL
#     page = browser_context.new_page()
#     page.goto(base_url)

#     # Yield the page to the test
#     yield page

#     # ------------------------------------------------------------------------
#     # After the test: manage artifacts (screenshots, videos, traces)
#     # ------------------------------------------------------------------------
#     test_name = request.node.name
#     test_failed = hasattr(request.node, "rep_call") and request.node.rep_call.failed

#     print(f"[RESULT] Test '{test_name}' result: {'[FAIL]' if test_failed else '[PASS]'}")

#     # Save and attach trace
#     if tracing_option in ["on", "retain-on-failure"]:
#         trace_path = f"reports/traces/{test_name}_trace.zip"
#         browser_context.tracing.stop(path=trace_path)
#         print(f"[SAVE] Trace saved: {trace_path}")

#         # Attach trace to Allure report if test failed
#         # Currently ZIP file is not supported to attach in Allure reports
#         # if test_failed:
#         #     allure.attach.file(
#         #         trace_path,
#         #         name=f"{test_name}_trace",
#         #         attachment_type=allure.attachment_type.ZIP
#         #     )
#         #     print("[ATTACH] Trace attached to Allure report")

#     # Take screenshot if test failed
#     if test_failed and screenshot_option in ["on", "only-on-failure"]:
#         screenshot_path = f"reports/screenshots/{test_name}.png"
#         page.screenshot(path=screenshot_path)
#         print(f"[SAVE] Screenshot saved: {screenshot_path}")

#         # Attach to Allure report
#         allure.attach.file(
#             screenshot_path,
#             name=f"{test_name}_screenshot",
#             attachment_type=allure.attachment_type.PNG
#         )
#         print("[ATTACH] Screenshot attached to Allure report")

#     # Attach video if available and test failed
#     if test_failed and video_option in ["on", "retain-on-failure"]:
#         video_path = page.video.path() if page.video else None
#         if video_path and Path(video_path).exists():
#             allure.attach.file(
#                 video_path,
#                 name=f"{test_name}_video",
#                 attachment_type=allure.attachment_type.WEBM
#             )
#             print("[ATTACH] Video attached to Allure report")


# chat gpt proivded

import pytest
import allure

from pathlib import Path
from playwright.sync_api import sync_playwright


# ========================================================================
# PYTEST + PLAYWRIGHT FRAMEWORK CONFIGURATION
# ========================================================================


# ------------------------------------------------------------------------
# STEP 1: GET CONFIGURATION VALUES
# ------------------------------------------------------------------------

def get_config_value(config, option_name):
    return config.getoption(option_name)


# ------------------------------------------------------------------------
# STEP 2: CAPTURE TEST EXECUTION RESULTS
# ------------------------------------------------------------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    setattr(item, f"rep_{report.when}", report)


# ------------------------------------------------------------------------
# STEP 3: BROWSER CONTEXT FIXTURE
# ------------------------------------------------------------------------

@pytest.fixture(scope="function")
def browser_context(request):

    browser_option = request.config.getoption("browser")

    if isinstance(browser_option, list):
        browser_name = browser_option[0] if browser_option else "chromium"
    else:
        browser_name = browser_option or "chromium"

    headed_flag = request.config.getoption("headed")
    video_option = request.config.getoption("video")

    print(f"\n[OK] Starting browser: {browser_name}")
    print(f"[OK] Headless mode: {not headed_flag} (headed={headed_flag})")

    playwright = sync_playwright().start()

    browser = None
    context = None

    try:

        # Launch browser
        if browser_name.lower() == "chromium":
            browser = playwright.chromium.launch(
                headless=not headed_flag
            )

        elif browser_name.lower() == "firefox":
            browser = playwright.firefox.launch(
                headless=not headed_flag
            )

        elif browser_name.lower() == "webkit":
            browser = playwright.webkit.launch(
                headless=not headed_flag
            )

        else:
            raise ValueError(
                f"Unsupported browser: {browser_name}"
            )

        # Create browser context
        if video_option in ["on", "retain-on-failure"]:

            context = browser.new_context(
                record_video_dir="reports/videos"
            )

        else:
            context = browser.new_context()

        yield context

    finally:

        print("\n[CLEANUP] Closing browser context...")

        if context:
            context.close()

        if browser:
            browser.close()

        playwright.stop()

        print("[CLEANUP] Browser and Playwright stopped.")


# ------------------------------------------------------------------------
# STEP 4: PAGE FIXTURE
# ------------------------------------------------------------------------

@pytest.fixture(scope="function")
def page(request, browser_context):

    # Read configuration
    base_url = request.config.getoption("base_url")
    screenshot_option = request.config.getoption("screenshot")
    tracing_option = request.config.getoption("tracing")
    video_option = request.config.getoption("video")

    # Create report directories
    screenshots_dir = Path("reports/screenshots")
    traces_dir = Path("reports/traces")
    videos_dir = Path("reports/videos")

    screenshots_dir.mkdir(parents=True, exist_ok=True)
    traces_dir.mkdir(parents=True, exist_ok=True)
    videos_dir.mkdir(parents=True, exist_ok=True)

    # Test details
    test_name = request.node.name

    # Create safe filename
    safe_test_name = test_name.replace("/", "_").replace("\\", "_")

    print(f"\n[INFO] Starting test: {test_name}")
    print(f"[INFO] Navigating to: {base_url}")

    # Start tracing
    if tracing_option in ["on", "retain-on-failure"]:

        browser_context.tracing.start(
            screenshots=True,
            snapshots=True,
            sources=True
        )

        print("[TRACE] Tracing started")

    # Create page
    page = browser_context.new_page()

    try:

        # Navigate to application
        page.goto(base_url)

        print("[INFO] Application opened successfully")

        yield page

    finally:

        # ---------------------------------------------------------------
        # STEP 4.1: CHECK TEST RESULT
        # ---------------------------------------------------------------

        test_failed = (
            hasattr(request.node, "rep_call")
            and request.node.rep_call.failed
        )

        print(f"[INFO] Test completed: {test_name}")

        # ---------------------------------------------------------------
        # STEP 4.2: CAPTURE SCREENSHOT
        # ---------------------------------------------------------------

        if test_failed and screenshot_option in [
            "on",
            "only-on-failure"
        ]:

            screenshot_path = (
                screenshots_dir / f"{safe_test_name}.png"
            )

            page.screenshot(
                path=str(screenshot_path),
                full_page=True
            )

            print(f"[SCREENSHOT] Saved: {screenshot_path}")

            allure.attach.file(
                str(screenshot_path),
                name=f"{test_name}_screenshot",
                attachment_type=allure.attachment_type.PNG
            )

        # ---------------------------------------------------------------
        # STEP 4.3: STOP TRACING AND SAVE TRACE ZIP
        # ---------------------------------------------------------------

        if tracing_option in ["on", "retain-on-failure"]:

            trace_path = (
                traces_dir / f"{safe_test_name}_trace.zip"
            )

            browser_context.tracing.stop(
                path=str(trace_path)
            )

            # Save trace for both PASS and FAIL when tracing=on
            # Save trace only for FAIL when retain-on-failure

            if test_failed or tracing_option == "on":

                print(f"[TRACE] Saved: {trace_path}")

                allure.attach.file(
                    str(trace_path),
                    name=f"{test_name}_trace",
                    attachment_type=allure.attachment_type.ZIP
                )

            else:

                # Delete trace after successful test
                trace_path.unlink(missing_ok=True)

                print(
                    "[TRACE] Successful test - trace deleted "
                    "(retain-on-failure mode)"
                )

        # ---------------------------------------------------------------
        # STEP 4.4: CAPTURE VIDEO
        # ---------------------------------------------------------------

        if page.video:

            video_path = Path(page.video.path())

            # Close page to finalize video recording
            page.close()

            if video_path.exists():

                if test_failed or video_option == "on":

                    print(f"[VIDEO] Saved: {video_path}")

                    allure.attach.file(
                        str(video_path),
                        name=f"{test_name}_video",
                        attachment_type=allure.attachment_type.WEBM
                    )

                else:

                    video_path.unlink(missing_ok=True)

        else:

            page.close()

        # ---------------------------------------------------------------
        # STEP 4.5: PRINT TEST RESULT
        # ---------------------------------------------------------------

        print(
            f"[RESULT] Test '{test_name}' result: "
            f"{'[FAIL]' if test_failed else '[PASS]'}"
        )

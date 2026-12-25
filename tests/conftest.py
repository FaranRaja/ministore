import pytest
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    if report.when == "call" and report.failed and hasattr(item, "driver"):
        item.driver.save_screenshot(f"/reports/{item.name}.png")

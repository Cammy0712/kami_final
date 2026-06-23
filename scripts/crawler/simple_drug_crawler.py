from playwright.sync_api import sync_playwright

def main():
    url = "https://open.fda.gov/"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(url)

        print("網頁標題：", page.title())

        browser.close()

if __name__ == "__main__":
    main()

"""
Browser MCP Server
Dependencies:
    pip install playwright
    playwright install chromium

Features:
    - Persistent Chromium / BrowserContext
    - Multi-tab management
    - JavaScript execution
    - Dynamic DOM extraction
    - Element interaction
    - Screenshot
    - Cookie / LocalStorage
"""

# 標準ライブラリ
import asyncio
from pathlib import Path
from typing import Optional

# 外部ライブラリ
from playwright.async_api import (
    async_playwright,
    Browser,
    BrowserContext,
    Page,
    TimeoutError as PlaywrightTimeoutError,
)

# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.init.mcp import MCPServer, Context

mcp = MCPServer("ブラウザ操作")
mcp.genre = "browser"


class BrowserManager:

    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.current_page: Optional[Page] = None
        self.lock = asyncio.Lock()
        self.headless = True
        self.timeout = 30000
        self.screenshot_dir = Path("./browser_screenshots")
        self.screenshot_dir.mkdir(
            parents=True,
            exist_ok=True
        )
        self.dialog_policy = "dismiss"
        self.last_dialog = None

    async def ensure_browser(self):
        async with self.lock:
            if self.browser and self.browser.is_connected():
                if self.context and not self.context.pages:
                    self.current_page = await self.context.new_page()
                return self.current_page

            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    "--disable-dev-shm-usage",
                    "--no-sandbox",
                ]
            )
            self.context = await self.browser.new_context(
                viewport={
                    "width": 1440,
                    "height": 900
                },
                locale="ja-JP",
                timezone_id="Asia/Tokyo",
            )

            self.context.set_default_timeout(self.timeout)
            self.context.set_default_navigation_timeout(self.timeout)
            self.context.on("page",self._on_new_page)
            self.current_page = await self.context.new_page()
            # self._register_page_events(self.current_page)
            return self.current_page

    def _on_new_page(self, page):
        self._register_page_events(page)
        self.current_page = page

    def _register_page_events(self, page):
        page.on(
            "dialog",
            lambda dialog: asyncio.create_task(
                self._handle_dialog(dialog)
            )
        )

    async def _handle_dialog(self, dialog):
        self.last_dialog = {
            "type": dialog.type,
            "message": dialog.message,
            "default_value": dialog.default_value,
        }

        if self.dialog_policy == "accept":
            await dialog.accept()

        else:
            await dialog.dismiss()


    async def get_page(self):
        await self.ensure_browser()
        if self.current_page is None:
            self.current_page = await self.context.new_page()

        if self.current_page.is_closed():
            pages = self.context.pages

            if pages:
                self.current_page = pages[-1]
            else:
                self.current_page = await self.context.new_page()

        return self.current_page

    async def select_page(self, index: int):
        await self.ensure_browser()
        pages = self.context.pages
        if index < 0 or index >= len(pages):
            raise ValueError("指定されたタブが存在しません")
        self.current_page = pages[index]
        return self.current_page

    async def close(self):
        async with self.lock:
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            self.browser = None
            self.context = None
            self.playwright = None
            self.current_page = None
        return True

    async def page_info(self):
        page = await self.get_page()
        return {
            "url": page.url,
            "title": await page.title(),
            "tabs": len(self.context.pages),
        }


# Global instance
browser = BrowserManager()

@mcp.instance.tool
def howto_use() -> str:
    """どのように関数を利用するかのリファレンス"""
    return """
        Webサイトを検索する
        1. browser_open("https://www.google.com")
        2. browser_wait_for("textarea[name='q']")
        3. browser_input("textarea[name='q']", "Python Playwright")
        4. browser_press_key("Enter", "textarea[name='q']")
        5. browser_wait("domcontentloaded")
        6. browser_get_snapshot()

        JavaScriptで生成されたデータを取得する
        1. await browser.execute_js("() => document.querySelector('#app').innerText")

        SPAの非同期描画を待つ
        1. browser_open("https://example.com")
        2. browser_wait_for("#app .result")
        3. browser_get_text("#app .result")
    """

@mcp.instance.tool
async def browser_start(headless: bool=True, timeout: int=30000):
    """
    Chromiumを起動する。
    headless=Falseでブラウザ画面を表示する。
    """

    browser.headless = headless
    browser.timeout = timeout

    await browser.ensure_browser()

    return {
        "success": True,
        "headless": headless,
        "timeout": timeout,
    }


@mcp.instance.tool
async def browser_close():
    """Chromiumを終了する"""
    await browser.close()
    return True


@mcp.instance.tool
async def browser_open(url: str,timeout: int=30000):
    """URLを開く。JavaScriptによるページ描画にも対応。待機30秒は30000msで指定する。
    """
    page = await browser.get_page()
    await page.goto(
        url,
        wait_until="domcontentloaded",
        timeout=timeout
    )
    return await browser.page_info()


@mcp.instance.tool
async def browser_reload():
    """ページを再読み込みする"""
    page = await browser.get_page()
    await page.reload(
        wait_until="domcontentloaded"
    )
    return await browser.page_info()


@mcp.instance.tool
async def browser_back():
    """前のページに戻る"""
    page = await browser.get_page()
    await page.go_back(
        wait_until="domcontentloaded"
    )
    return await browser.page_info()


@mcp.instance.tool
async def browser_forward():
    """次のページに進む"""
    page = await browser.get_page()
    await page.go_forward(
        wait_until="domcontentloaded"
    )
    return await browser.page_info()


@mcp.instance.tool
async def browser_get_page():
    """現在のページ情報を取得する"""
    return await browser.page_info()


# =========================================================
# Tab Management
# =========================================================

@mcp.instance.tool
async def browser_new_tab(url: str = "about:blank"):
    """新しいタブを作成する"""
    await browser.ensure_browser()
    page = await browser.context.new_page()
    await page.goto(
        url,
        wait_until="domcontentloaded"
    )
    browser.current_page = page
    return await browser.page_info()


@mcp.instance.tool
async def browser_close_tab():
    """現在のタブを閉じる"""
    page = await browser.get_page()
    await page.close()
    pages = browser.context.pages
    browser.current_page = pages[-1] if pages else None
    if not pages:
        browser.current_page = await browser.context.new_page()
    return await browser.page_info()


@mcp.instance.tool
async def browser_select_tab(index: int):
    """タブを切り替える。indexは0始まり"""
    await browser.select_page(index)
    return await browser.page_info()


@mcp.instance.tool
async def browser_list_tabs():
    """開いているタブの一覧"""
    await browser.ensure_browser()
    result = []
    for index, page in enumerate(browser.context.pages):
        result.append({
            "index": index,
            "url": page.url,
            "title": await page.title(),
            "active": page == browser.current_page,
            "closed": page.is_closed(),
        })
    return result

@mcp.instance.tool
async def browser_get_html(selector: str = "html", timeout: int = 30000):
    """
    HTMLを取得する。
    JavaScript実行後のDOMを取得する。
    待機30秒は30000msで指定する。
    """
    page = await browser.get_page()
    locator = page.locator(selector)
    await locator.wait_for(
        state="attached",
        timeout=timeout
    )
    return await locator.evaluate(
        "(element) => element.outerHTML"
    )


@mcp.instance.tool
async def browser_get_text(selector: str="body",timeout: int = 30000):
    """指定した要素のテキストを取得する。待機30秒は30000msで指定する。
    id指定は接頭語「#」でclass指定は「.」を接頭語とする。
    ```
    # Example セレクターの例
    id="sample" -> "#sample"
    class="sample" -> ".sample"
    ```"""
    page = await browser.get_page()
    locator = page.locator(selector)
    await locator.wait_for(
        state="attached",
        timeout=timeout
    )
    return await locator.inner_text()


@mcp.instance.tool
async def browser_get_title():
    """ページタイトルを取得する"""
    page = await browser.get_page()
    return await page.title()


@mcp.instance.tool
async def browser_get_url():
    """現在のURLを取得する"""
    page = await browser.get_page()
    return page.url


@mcp.instance.tool
async def browser_get_snapshot():
    """
    DOM構造を取得する。
    画面のテキストとリンク・ボタンを抽出する。
    """
    page = await browser.get_page()
    return await page.evaluate("""
    () => {

        const elements = [
            ...document.querySelectorAll(
                'a, button, input, textarea, select, [role]'
            )
        ];

        return {
            url: location.href,
            title: document.title,
            text: document.body?.innerText || "",

            elements: elements.map((el, index) => ({
                index: index,
                tag: el.tagName.toLowerCase(),
                type: el.getAttribute("type"),
                role: el.getAttribute("role"),
                text: el.innerText || el.value || "",
                placeholder: el.getAttribute("placeholder"),
                href: el.getAttribute("href"),
                name: el.getAttribute("name"),
                id: el.id,
                class: el.className?.toString() || "",
                disabled: !!el.disabled,
            }))
        };
    }
    """)


# =========================================================
# Element Search
# =========================================================

@mcp.instance.tool
async def browser_find_element(selector: str, timeout: int = 30000):
    """要素が存在するか確認する。待機30秒は30000msで指定する。
    id指定は接頭語「#」でclass指定は「.」を接頭語とする。
    ```
    # Example セレクターの例
    id="sample" -> "#sample"
    class="sample" -> ".sample"
    ```
    """
    page = await browser.get_page()
    locator = page.locator(selector)
    await locator.wait_for(
        state="attached",
        timeout=timeout
    )
    return {
        "count": await locator.count(),
        "visible": await locator.first.is_visible(),
    }


@mcp.instance.tool
async def browser_get_element_info(selector: str):
    """要素の属性・状態を取得する
    id指定は接頭語「#」でclass指定は「.」を接頭語とする。
    ```
    # Example セレクターの例
    id="sample" -> "#sample"
    class="sample" -> ".sample"
    ```
    """
    page = await browser.get_page()
    locator = page.locator(selector)
    await locator.wait_for(state="attached")
    return await locator.first.evaluate("""
    el => ({
        tag: el.tagName.toLowerCase(),
        text: el.textContent,
        innerText: el.innerText,
        html: el.innerHTML,
        attributes: Object.fromEntries(
            Array.from(el.attributes).map(
                a => [a.name, a.value]
            )
        ),
        visible: !!(
            el.offsetWidth ||
            el.offsetHeight ||
            el.getClientRects().length
        ),
        disabled: !!el.disabled,
        value: el.value ?? null,
        checked: el.checked ?? null,
    })
    """)


@mcp.instance.tool
async def browser_get_elements(selector: str, limit: int = 100):
    """
    複数要素の情報を取得する。id指定は接頭語「#」でclass指定は「.」を接頭語とする。
    ```
    # Example セレクターの例
    id="sample" -> "#sample"
    class="sample" -> ".sample"
    ```
    """
    page = await browser.get_page()
    locator = page.locator(selector)
    count = min(await locator.count(), max(0, limit))
    result = []
    for i in range(count):
        item = locator.nth(i)
        result.append({
            "index": i,
            "text": await item.inner_text(),
            "html": await item.evaluate(
                "(el) => el.outerHTML"
            ),
        })
    return result


# =========================================================
# Element Operations
# =========================================================

@mcp.instance.tool
async def browser_click(selector: str, timeout: int = 30000):
    """要素をクリックする。待機30秒は30000msで指定する。
    id指定は接頭語「#」でclass指定は「.」を接頭語とする。
    ```
    # Example セレクターの例
    id="sample" -> "#sample"
    class="sample" -> ".sample"
    ```
    """
    page = await browser.get_page()
    await page.locator(selector).click(timeout=timeout)
    return await browser.page_info()


@mcp.instance.tool
async def browser_input(selector: str, text: str, timeout: int = 30000):
    """入力欄にテキストを入力する。待機30秒は30000msで指定する。"""
    page = await browser.get_page()
    await page.locator(selector).fill(text,timeout=timeout)
    return True

@mcp.instance.tool
async def browser_type(selector: str, text: str, delay: int = 50):
    """文字を1文字ずつ入力する"""
    page = await browser.get_page()
    await page.locator(selector).press_sequentially(text,delay=delay)
    return True


@mcp.instance.tool
async def browser_select(selector: str, value: str):
    """セレクトボックスを選択する"""
    page = await browser.get_page()
    return await page.locator(selector).select_option(value=value)

@mcp.instance.tool
async def browser_check(selector: str):
    """チェックボックスをONにする"""
    page = await browser.get_page()
    await page.locator(selector).check()
    return True

@mcp.instance.tool
async def browser_uncheck(selector: str):
    """チェックボックスをOFFにする"""
    page = await browser.get_page()
    await page.locator(selector).uncheck()
    return True

@mcp.instance.tool
async def browser_hover(selector: str):
    """マウスオーバー"""
    page = await browser.get_page()
    await page.locator(selector).hover()
    return True


@mcp.instance.tool
async def browser_press_key(key: str, selector: str = "body"):
    """キーボード操作"""
    page = await browser.get_page()
    await page.locator(selector).press(key)
    return True


@mcp.instance.tool
async def browser_scroll(direction: str = "down", amount: int = 500):
    """画面をスクロールする"""
    page = await browser.get_page()
    x = 0
    y = amount if direction == "down" else -amount
    await page.mouse.wheel(x, y)
    return True

@mcp.instance.tool
async def browser_execute_js(script: str):
    """
    # Outline:
        JavaScriptを実行する。
    # Example:
    ```
        () => document.title
        () => document.body.innerText
        () => window.location.href
    ```
    """
    page = await browser.get_page()
    return await page.evaluate(script)


@mcp.instance.tool
async def browser_wait_for_function(script: str, timeout: int = 30000):
    """JavaScriptの条件が成立するまで待機"""
    page = await browser.get_page()
    await page.wait_for_function(script, timeout=timeout)
    return True

@mcp.instance.tool
async def browser_wait_for(selector: str, state: str = "visible", timeout: int = 30000):
    """
    # Outline
        要素が指定状態になるまで待機する。
        state:
            - attached
            - detached
            - visible
            - hidden
    """
    page = await browser.get_page()
    locator = page.locator(selector)
    await locator.wait_for(state=state,timeout=timeout)
    return {
        "success": True,
        "selector": selector,
        "state": state,
        "text": (
            await locator.first.inner_text()
            if state in ("attached", "visible")
            else ""
        )
    }

@mcp.instance.tool
async def browser_wait_for_url(url: str, timeout: int = 30000):
    """指定URLになるまで待機"""
    page = await browser.get_page()
    await page.wait_for_url(url,timeout=timeout)
    return page.url

@mcp.instance.tool
async def browser_wait(state: str = "domcontentloaded"):
    """
    ページの読み込み状態を待機。
    load
    domcontentloaded
    networkidle
    """
    page = await browser.get_page()
    await page.wait_for_load_state(state)
    return True

@mcp.instance.tool
async def browser_wait_time(milliseconds: int = 1000):
    """指定時間待機。デバッグ用途"""
    page = await browser.get_page()
    await page.wait_for_timeout(max(0, milliseconds))
    return True

@mcp.instance.tool
async def browser_screenshot(full_page: bool = False):
    """スクリーンショットを保存する"""
    page = await browser.get_page()
    path = browser.screenshot_dir / "screenshot.png"
    await page.screenshot(path=str(path),full_page=full_page)
    return str(path.resolve())

@mcp.instance.tool
async def browser_set_dialog_policy(action: str = "dismiss"):
    """
    ダイアログの処理方法を設定。
    accept: 自動承認
    dismiss: 自動拒否
    """
    if action not in ("accept", "dismiss"):
        raise ValueError("accept または dismiss を指定してください")
    browser.dialog_policy = action
    return True


@mcp.instance.tool
async def browser_get_last_dialog():
    """最後に発生したダイアログの情報"""
    return browser.last_dialog or {}

@mcp.instance.tool
async def browser_get_cookies():
    """Cookie一覧を取得する"""
    await browser.ensure_browser()
    return await browser.context.cookies()

@mcp.instance.tool
async def browser_clear_cookies():
    """Cookieを削除する"""
    await browser.ensure_browser()
    await browser.context.clear_cookies()
    return True

@mcp.instance.tool
async def browser_get_local_storage():
    """現在のページのLocalStorageを取得する"""
    page = await browser.get_page()
    return await page.evaluate("""
    () => {
        const result = {};

        for (let i = 0; i < localStorage.length; i++) {
            const key = localStorage.key(i);
            result[key] = localStorage.getItem(key);
        }

        return result;
    }
    """)

@mcp.instance.tool
async def browser_get_status():
    """ブラウザの状態を取得する"""
    if not browser.browser:
        return {
            "running": False
        }

    if not browser.browser.is_connected():
        return {
            "running": False
        }

    return {
        "running": True,
        "tabs": len(browser.context.pages),
        "current": await browser.page_info(),
    }

if __name__ == "__main__":

    mcp.run()

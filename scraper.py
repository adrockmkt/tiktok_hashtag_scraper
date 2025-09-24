from playwright.sync_api import sync_playwright
import os
import time
import sys

def scrape_hashtag(hashtag, limit=10, output="results.txt"):
    url = f"https://www.tiktok.com/tag/{hashtag}"
    os.makedirs("outputs", exist_ok=True)
    state_path = "tiktok_state.json"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context_args = {
            "user_agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "viewport": {"width": 1280, "height": 800}
        }

        if os.path.exists(state_path):
            context_args["storage_state"] = state_path

        context = browser.new_context(**context_args)
        page = context.new_page()

        if not os.path.exists(state_path):
            # Open TikTok homepage for login
            page.goto("https://www.tiktok.com/login")
            print("[ℹ] Por favor, faça login manualmente na página do TikTok.")
            input("[ℹ] Faça login no navegador e pressione Enter quando terminar...")

            if "/login" not in page.url:
                context.storage_state(path=state_path)
                print(f"[✔] Estado de login salvo automaticamente em {state_path}")
            else:
                context.storage_state(path=state_path)
                print(f"[⚠] Você ainda está na página de login, mas o estado foi salvo manualmente em {state_path} para continuar.")

            # Validation step: reload page and check if logged in
            page.reload()
            time.sleep(3)
            if "/login" in page.url:
                print("[⚠] Sessão inválida ou cookies expirados. Por favor, tente fazer login novamente.")
                browser.close()
                sys.exit(1)

        page.goto(url)

        # Parte responsável pela rolagem automática para carregar mais vídeos
        for _ in range(5):
            page.evaluate("window.scrollBy(0, window.innerHeight);")
            page.wait_for_timeout(2000)

        # esperar os vídeos carregarem
        try:
            page.wait_for_selector("a[href*='/video/']", timeout=10000)
        except:
            print("[⚠] Nenhum vídeo encontrado dentro do tempo limite.")

        html = page.content()
        with open("outputs/debug_rendered.html", "w", encoding="utf-8") as f:
            f.write(html)
        print(f"[DEBUG] Página renderizada salva em outputs/debug_rendered.html")

        anchors = page.query_selector_all("a[href*='/video/']")
        links = []
        for a in anchors:
            href = a.get_attribute("href")
            if href and href.startswith("https://www.tiktok.com/") and href not in links:
                links.append(href)
            if len(links) >= limit:
                break

        filepath = os.path.join("outputs", output)
        with open(filepath, "w", encoding="utf-8") as f:
            for link in links:
                f.write(f"{link}\n")

        print(f"[✔] {len(links)} links salvos em {filepath}")

if __name__ == "__main__":
    hashtag = input("Digite a hashtag sem o #: ")
    scrape_hashtag(hashtag)
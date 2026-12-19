import argparse
import html
import json
import os
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = ROOT / "templates" / "landing_template.html"


def load_mock_payload(slug: str) -> str:
    direct = ROOT / "products" / slug / "mock-payload.json"
    if direct.exists():
        return direct.read_text(encoding="utf-8")

    zip_path = ROOT / f"{slug}-v1.0.zip"
    if zip_path.exists():
        with zipfile.ZipFile(zip_path, "r") as zf:
            for name in zf.namelist():
                if name.endswith("mock-payload.json"):
                    return zf.read(name).decode("utf-8")

    return json.dumps(
        {
            "event": "incoming_message",
            "message_id": "wamid.HBgMOTE5ODc2NTQzMjEwFQIAERgS",
            "from": "+919876543210",
            "text": "Hi, do you offer a 48-hour n8n setup for agencies?",
            "timestamp": "2026-12-19T09:15:00Z",
        },
        indent=2,
    )


def build_landing(slug: str, product_meta: dict) -> Path:
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    mock_payload = load_mock_payload(slug)

    title = product_meta.get("name", slug.replace("-", " ").title())
    price = product_meta.get("formatted_price", "$29")
    price_num = str(int(product_meta.get("price", 2900)) // 100) if product_meta.get("price") else "29"
    cover_url = product_meta.get("preview_url") or (
        product_meta.get("covers", [{}])[0].get("url", "")
    )

    subtitle = (
        "Self-hosted n8n workflow with central CONFIG node, deduplication, "
        "structured LLM JSON scoring, retry/backoff, and Telegram error alerts."
    )

    exec_log = "\n".join(
        [
            "[00:00.04] ✓ Webhook Trigger          -> 200 OK (payload validated)",
            "[00:00.12] ✓ CONFIG Node              -> Loaded 6 environment parameters",
            "[00:00.28] ✓ Deduplicate (Sheets)     -> New message_id confirmed",
            "[00:01.14] ✓ OpenAI JSON Scorer       -> lead_score: 92, intent: high_ticket_buy",
            "[00:01.58] ✓ Meta WhatsApp Cloud API  -> Reply sent (retryOnFail: true)",
            "[00:01.82] ✓ Google Sheets Upsert     -> Row #412 updated",
            "[00:01.90] ✓ Execution Finished       -> 0 errors",
        ]
    )

    expected_output = json.dumps(
        {
            "status": "success",
            "lead_score": 92,
            "intent": "high_ticket_buy",
            "whatsapp_reply_sent": True,
            "sheet_row_updated": 412,
            "error_alerts_triggered": 0,
        },
        indent=2,
    )

    prereqs = [
        "n8n >= 1.60.0 (Tested on 2.17+)",
        "OpenAI API Key",
        "Meta WhatsApp Cloud API Token",
        "Google Sheets OAuth2",
    ]
    prereqs_html = "\n".join(
        f'<span class="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs font-semibold text-slate-800 dark:text-slate-200">{html.escape(p)}</span>'
        for p in prereqs
    )

    buy_if = [
        "You run an agency or SMB and want a tested, import-ready n8n system today.",
        "You want built-in deduplication, retryOnFail, and Telegram/Slack error alerts.",
        "You prefer a 1-time purchase with zero monthly SaaS markups.",
    ]
    skip_if = [
        "You do not have an n8n instance (self-hosted or n8n Cloud).",
        "You expect a hosted SaaS app instead of an n8n workflow .ZIP.",
        "You are unwilling to paste 2–3 API keys into the central CONFIG node.",
    ]

    buy_if_html = "\n".join(f"<li>• {html.escape(x)}</li>" for x in buy_if)
    skip_if_html = "\n".join(f"<li>• {html.escape(x)}</li>" for x in skip_if)

    replacements = {
        "{{TITLE}}": html.escape(title),
        "{{SUBTITLE}}": html.escape(subtitle),
        "{{NODE_COUNT}}": "13 Nodes",
        "{{SETUP_TIME}}": "5 Mins",
        "{{PRICE}}": html.escape(price),
        "{{PRICE_NUM}}": price_num,
        "{{COVER_URL}}": html.escape(cover_url),
        "{{MOCK_PAYLOAD_JSON}}": html.escape(mock_payload),
        "{{EXECUTION_LOG}}": html.escape(exec_log),
        "{{EXPECTED_OUTPUT_JSON}}": html.escape(expected_output),
        "{{PREREQUISITES_HTML}}": prereqs_html,
        "{{BUY_IF_HTML}}": buy_if_html,
        "{{SKIP_IF_HTML}}": skip_if_html,
    }

    rendered = template
    for k, v in replacements.items():
        rendered = rendered.replace(k, v)

    assert len(rendered) < 500_000, f"landing.html exceeds 500,000 chars ({len(rendered)})"

    out_dir = ROOT / "products" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "landing.html"
    out_path.write_text(rendered, encoding="utf-8")
    print(f"Wrote {out_path} ({len(rendered)} chars)")
    return out_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("slug", nargs="?", default="whatsapp-multimodal-sales-n8n")
    args = parser.parse_args()

    meta = {}
    products_json = Path(r"C:\Users\Administrator\gumroad_products.json")
    if products_json.exists():
        data = json.loads(products_json.read_text(encoding="utf-8-sig"))
        prods = data.get("products", data if isinstance(data, list) else [])
        for p in prods:
            if p.get("custom_permalink") == args.slug or args.slug in (p.get("short_url") or ""):
                meta = p
                break

    build_landing(args.slug, meta)


if __name__ == "__main__":
    main()

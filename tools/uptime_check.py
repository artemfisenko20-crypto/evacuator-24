#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""uptime_check.py - free watchdog for the Evacuator 24 site.

Checks the primary (GitHub Pages) and mirror (Surge) copies:
  - homepage returns 200 and contains the "Эвакуатор 24" marker;
  - 3D model (GLB) and JS bundle return 200 with sane sizes.

State (monitor/status.json, monitor/heartbeat.txt) is committed by the
GitHub Actions workflow. On failures the script creates/comments on a GitHub
issue labelled "uptime" (and mentions the repo owner); on recovery it comments
and closes the issue. No third-party accounts or paid services are used.

Usage:
  python tools/uptime_check.py                # production run (workflow)
  python tools/uptime_check.py --dry-run      # no git/GitHub writes
  SIMULATE=primary python tools/uptime_check.py --dry-run
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SITES = [
    ("primary", "https://artemfisenko20-crypto.github.io/evacuator-24/"),
    ("mirror", "https://evacuator-24.surge.sh/"),
]
# asset key, relative path, minimum sane size in bytes
ASSETS = [
    ("glb_bytes", "assets/models/tow-truck-24.glb", 15_000_000),
    ("bundle_bytes", "assets/js/app.bundle.js", 500_000),
]
MARKER = "Эвакуатор 24"
RETRIES = 3
TIMEOUT = 20
UA = "Evacuator24-UptimeWatchdog/1.0 (+GitHub Actions)"
LABEL = "uptime"
RUN_URL = os.environ.get("RUN_URL", "")
REPO = os.environ.get("GITHUB_REPOSITORY", "artemfisenko20-crypto/evacuator-24")
OWNER = REPO.split("/")[0]


def now_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def http(url, method="GET"):
    req = urllib.request.Request(
        url,
        method=method,
        headers={"User-Agent": UA, "Cache-Control": "no-cache", "Accept": "*/*"},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        body = resp.read() if method == "GET" else b""
        return resp.status, dict(resp.headers), body


def fetch_asset_size(url, min_size):
    """GET the first KB of an asset (Range) and return its total size.

    Using Range instead of HEAD avoids CDNs that answer HEAD with
    Content-Length: 0, and also proves that real bytes are being served.
    """
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Cache-Control": "no-cache", "Accept": "*/*", "Range": "bytes=0-1023"},
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        status = resp.status
        chunk = resp.read(2048)
        content_range = resp.headers.get("Content-Range") or ""
        if status not in (200, 206):
            raise RuntimeError("HTTP %s" % status)
        if not chunk:
            raise RuntimeError("empty response")
        total = None
        if "/" in content_range:
            try:
                total = int(content_range.rsplit("/", 1)[1])
            except ValueError:
                total = None
        if total is None:
            cl = resp.headers.get("Content-Length")
            total = int(cl) if cl and cl.isdigit() else len(chunk)
        if total < min_size:
            raise RuntimeError("too small: %s bytes" % total)
        return total


def check_site(name, base, simulate):
    res = {
        "name": name,
        "url": base,
        "ok": False,
        "error": None,
        "latency_ms": None,
        "home_bytes": None,
        "glb_bytes": None,
        "bundle_bytes": None,
        "attempts": 0,
        "simulated": False,
    }
    for attempt in range(1, RETRIES + 1):
        res["attempts"] = attempt
        t0 = time.time()
        try:
            tstamp = "%.0f" % time.time()
            status, _headers, body = http("%s?uptime=%s" % (base, tstamp), "GET")
            text = body.decode("utf-8", errors="replace")
            if status != 200:
                raise RuntimeError("homepage HTTP %s" % status)
            if MARKER not in text:
                raise RuntimeError("homepage marker not found")
            res["home_bytes"] = len(body)
            for key, rel, min_size in ASSETS:
                res[key] = fetch_asset_size("%s%s?uptime=%s" % (base, rel, tstamp), min_size)
            res["ok"] = True
            res["error"] = None
            res["latency_ms"] = int((time.time() - t0) * 1000)
            break
        except Exception as exc:  # noqa: BLE001 - report any network/HTTP error
            res["ok"] = False
            res["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:240])
            res["latency_ms"] = int((time.time() - t0) * 1000)
            if attempt < RETRIES:
                time.sleep(4)
    if name in simulate or "all" in simulate:
        res["ok"] = False
        res["simulated"] = True
        res["error"] = "simulated failure (workflow_dispatch)"
    return res


def fmt_bytes(n):
    if n is None:
        return "—"
    if n >= 1_000_000:
        return "%.1f МБ" % (n / 1_000_000)
    if n >= 1000:
        return "%.0f КБ" % (n / 1000)
    return "%s Б" % n


def summary_table(results):
    lines = [
        "| Площадка | Адрес | Статус | Время | GLB | Бандл | Ошибка |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in results:
        state = "OK" if r["ok"] else "**FAIL**"
        err = (r["error"] or "—").replace("|", "\\|")
        lines.append(
            "| %s | %s | %s | %s мс | %s | %s | %s |"
            % (
                r["name"],
                r["url"],
                state,
                r["latency_ms"] if r["latency_ms"] is not None else "—",
                fmt_bytes(r["glb_bytes"]),
                fmt_bytes(r["bundle_bytes"]),
                err,
            )
        )
    return "\n".join(lines)


def incident_body(results, status, failing, when):
    working = [r["name"] for r in results if r["ok"]]
    down = [r["name"] for r in results if not r["ok"]]
    lines = [
        "## ⚠️ Проблема с доступностью сайта «Эвакуатор 24»",
        "",
        "- **Проверка:** %s" % when,
        "- **Статус:** `%s`" % status,
        "- **Работают:** %s" % (", ".join(working) if working else "нет"),
        "- **Недоступны:** %s" % ", ".join(down),
    ]
    if RUN_URL:
        lines.append("- **Лог запуска:** %s" % RUN_URL)
    lines += ["", summary_table(results), ""]
    if any(r.get("simulated") for r in results):
        lines += [
            "> 🧪 Это **тестовый запуск** (`workflow_dispatch` с параметром `simulate`): "
            "сбой сымитирован, чтобы проверить создание issue и уведомление. "
            "Следующий обычный запуск закроет issue.",
            "",
        ]
    lines += [
        "### Что делать",
        "",
        "- Если недоступен только **primary** (GitHub Pages) — временно давайте клиентам зеркало: "
        "https://evacuator-24.surge.sh/",
        "- Если недоступно только **mirror** (Surge) — основной сайт продолжает работать: "
        "https://artemfisenko20-crypto.github.io/evacuator-24/",
        "- Если недоступны **оба** — проверьте лог запуска и статус сервисов, затем переопубликуйте: "
        "`gh workflow run pages.yml` или `npx --yes surge ./site evacuator-24.surge.sh` "
        "(после Surge удалить `site\\CNAME`, чтобы не сломать GitHub Pages).",
        "",
        "Issue создаётся автоматически workflow «Uptime watchdog» (проверка каждые ~15 минут). "
        "При восстановлении бот добавит комментарий и закроет issue.",
        "",
        "---",
        "🙋 @%s — проверьте статус сайта и, если основной адрес лежит дольше нескольких минут, "
        "временно давайте клиентам зеркало." % OWNER,
    ]
    return "\n".join(lines)


def update_body(results, status, when):
    down = [r["name"] for r in results if not r["ok"]]
    return "\n".join(
        [
            "🔄 **Статус изменился:** `%s` (%s). Недоступны: %s."
            % (status, when, ", ".join(down) if down else "—"),
            "",
            summary_table(results),
            "",
            "Лог: %s" % (RUN_URL or "—"),
        ]
    )


def recovery_comment(results, when):
    ok = [r["name"] for r in results if r["ok"]]
    return "\n".join(
        [
            "✅ **Доступность восстановлена** (%s)." % when,
            "",
            "Снова отвечают: %s. Домашняя страница, 3D-модель (GLB) и JS-бандл проверены." % ", ".join(ok),
            "",
            summary_table(results),
            "",
            "Лог: %s" % (RUN_URL or "—"),
        ]
    )


def gh(*args, check=True):
    proc = subprocess.run(
        ["gh", *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=os.environ.copy(),
    )
    if check and proc.returncode != 0:
        raise RuntimeError("gh %s failed: %s" % (" ".join(args), proc.stderr.strip()[:400]))
    return proc


def gh_issue_list():
    proc = gh(
        "issue",
        "list",
        "--state",
        "open",
        "--label",
        LABEL,
        "--limit",
        "10",
        "--json",
        "number,title",
    )
    return json.loads(proc.stdout or "[]")


def append_summary(text):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")


def set_output(**values):
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            for key, val in values.items():
                fh.write("%s=%s\n" % (key, val))


def main():
    parser = argparse.ArgumentParser(description="Uptime watchdog for Evacuator 24")
    parser.add_argument("--dry-run", action="store_true", help="do not call gh / do not write state")
    parser.add_argument("--state-dir", default=str(ROOT / "monitor"))
    parser.add_argument(
        "--site",
        action="append",
        default=[],
        metavar="NAME=URL",
        help="override sites (for local tests)",
    )
    args = parser.parse_args()

    sites = list(DEFAULT_SITES)
    if args.site:
        sites = []
        for item in args.site:
            name, _, url = item.partition("=")
            sites.append((name, url))
    simulate = {
        s.strip().lower()
        for s in (os.environ.get("SIMULATE") or "").split(",")
        if s.strip()
    }

    state_dir = Path(args.state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    status_path = state_dir / "status.json"
    heartbeat_path = state_dir / "heartbeat.txt"
    prev = {}
    if status_path.is_file():
        try:
            prev = json.loads(status_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - corrupt state is treated as empty
            prev = {}
    prev_status = prev.get("status")
    prev_failing = sorted(prev.get("failing") or [])

    when = now_utc()
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results = [check_site(name, url, simulate) for name, url in sites]
    failing = sorted(r["name"] for r in results if not r["ok"])
    ok_count = len(results) - len(failing)
    if ok_count == len(results):
        status = "up"
    elif ok_count == 0:
        status = "down"
    else:
        status = "degraded"
    changed = (status != prev_status) or (failing != prev_failing)

    notify_error = None
    open_issue = None

    if args.dry_run:
        print("DRY-RUN status=%s failing=%s changed=%s" % (status, failing, changed))
        if status != "up":
            print("DRY-RUN would create/update issue:\n" + incident_body(results, status, failing, when))
        else:
            print("DRY-RUN would close any open uptime issue (if present).")
    else:
        try:
            gh("label", "create", LABEL, "--color", "FFB020", "--description",
               "Мониторинг доступности сайта (watchdog)", "--force")
            issues = gh_issue_list()
            if issues:
                open_issue = int(issues[0]["number"])
            if status != "up":
                body = incident_body(results, status, failing, when)
                if open_issue is None:
                    proc = gh(
                        "issue", "create",
                        "--title", "⚠️ Эвакуатор 24: сайт недоступен (%s)" % ", ".join(
                            r["name"] for r in results if not r["ok"]
                        ),
                        "--label", LABEL,
                        "--body", body,
                    )
                    url = (proc.stdout or "").strip().splitlines()[-1] if proc.stdout else ""
                    try:
                        open_issue = int(url.rstrip("/").split("/")[-1])
                    except ValueError:
                        open_issue = -1
                elif changed:
                    gh("issue", "comment", str(open_issue), "--body", update_body(results, status, when))
            elif open_issue is not None:
                gh("issue", "comment", str(open_issue), "--body", recovery_comment(results, when))
                gh("issue", "close", str(open_issue))
                open_issue = None
        except Exception as exc:  # noqa: BLE001 - notification failure must not hide site status
            notify_error = "%s: %s" % (type(exc).__name__, str(exc)[:300])
            print("NOTIFY ERROR: " + notify_error, file=sys.stderr)

    state = {
        "status": status,
        "failing": failing,
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "open_issue": open_issue,
        "sites": {
            r["name"]: {
                "url": r["url"],
                "ok": r["ok"],
                "latency_ms": r["latency_ms"],
                "glb_bytes": r["glb_bytes"],
                "bundle_bytes": r["bundle_bytes"],
                "home_bytes": r["home_bytes"],
                "error": r["error"],
                "simulated": r["simulated"],
            }
            for r in results
        },
        "watchdog": "GitHub Actions .github/workflows/uptime.yml",
        "instructions": "docs: keys/deploy-info.md; mirror: https://evacuator-24.surge.sh/",
    }
    if not args.dry_run:
        status_path.write_text(json.dumps(state, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        heartbeat_path.write_text(today + "\n", encoding="utf-8")

    table = summary_table(results)
    print("STATUS %s; failing=%s; changed=%s; simulated=%s" % (status, failing, changed, sorted(simulate)))
    print(table)
    if notify_error:
        print("NOTIFY_ERROR " + notify_error)

    icon = "✅" if status == "up" else ("🛑" if status == "down" else "⚠️")
    append_summary(
        "### %s Uptime watchdog: `%s` (%s)\n\n%s\n\n%s"
        % (icon, status, when, table, ("⚠️ Ошибка уведомления: `%s`" % notify_error) if notify_error else "")
    )
    set_output(status=status, changed="true" if changed else "false", failing=",".join(failing))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())

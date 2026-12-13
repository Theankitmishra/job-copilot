"""CLI entrypoint for Ankit's Automated Job Search & Application Packet Copilot."""

from __future__ import annotations

import argparse
import pathlib
import sys
from typing import List, Optional

try:
    from job_copilot.dashboard import render_dashboard
    from job_copilot.drafter import generate_application_packet
    from job_copilot.pdf_verifier import verify_compiled_pdf
    from job_copilot.scraper import (
        load_jobs_db,
        save_jobs_db,
        scrape_all_sources,
        upsert_evaluated_job,
    )
    from job_copilot.url_fetcher import fetch_public_job_page
except ImportError:  # Standalone GitHub clone execution (`python3 -m cli ...`)
    from dashboard import render_dashboard
    from drafter import generate_application_packet
    from pdf_verifier import verify_compiled_pdf
    from scraper import (
        load_jobs_db,
        save_jobs_db,
        scrape_all_sources,
        upsert_evaluated_job,
    )
    from url_fetcher import fetch_public_job_page


def cmd_scrape(limit: int, prepare_top: int) -> int:
    print("Fetching fresh AI/ML, Python, Data & Cloud jobs from Remotive, Arbeitnow & Himalayas...")
    ranked = scrape_all_sources(limit_per_source=limit)

    db = load_jobs_db()
    prepared_cnt = 0
    for rec in ranked:
        if prepared_cnt >= prepare_top:
            break
        if rec["evaluation"]["verdict"] in ("APPLY_NOW", "STRETCH_FIT"):
            pkt = generate_application_packet(rec)
            db["jobs"][rec["job_id"]]["packet"] = {
                "packet_dir": pkt["packet_dir"],
                "short_pitch": pkt["short_pitch"],
                "cover_text": pkt["cover_text"],
                "source_template": pkt["source_template"],
            }
            prepared_cnt += 1
    save_jobs_db(db)

    ranked_final = sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True)
    dash = render_dashboard(ranked_final)

    apply_now = [j for j in ranked_final if j["evaluation"]["verdict"] == "APPLY_NOW"]
    print(f"\nTotal Tracked: {len(ranked_final)} | APPLY_NOW: {len(apply_now)} | Prepared Packets: {prepared_cnt}")
    print("\nTop 10 Best Matches:")
    for idx, j in enumerate(ranked_final[:10], 1):
        ev = j["evaluation"]
        ko = f" | Knockouts: {', '.join(ev['knockouts'])}" if ev["knockouts"] else ""
        print(
            f"  {idx:2d}. [{ev['fit_score']:2d}/100 | {ev['verdict']:13s}] "
            f"{j['title']} @ {j['company']} ({j['location']}) -> CV: {ev['recommended_tex']}{ko}"
        )
    print(f"\nInteractive Dashboard Ready: {dash}")
    return 0


def cmd_add(title: str, company: str, url: str, location: str, jd_text: str, status: str) -> int:
    if not jd_text.strip() and url.startswith(("http://", "https://")):
        print(f"Fetching public posting via robots.txt-compliant fetcher: {url}")
        fetched = fetch_public_job_page(url)
        if not fetched.ok:
            print(f"Could not auto-fetch JD ({fetched.error}). Pass --jd or --jd-file instead.")
            return 1
        jd_text = fetched.guard.cleaned_text
        if fetched.guard.warnings:
            print(f"Posting Guard Alerts: {fetched.guard.warnings}")

    db = load_jobs_db()
    rec = upsert_evaluated_job(
        db,
        {
            "source": "manual",
            "title": title,
            "company": company,
            "location": location,
            "apply_url": url,
            "description": jd_text,
        },
        status_override=status,
    )
    pkt = generate_application_packet(rec)
    db["jobs"][rec["job_id"]]["packet"] = {
        "packet_dir": pkt["packet_dir"],
        "short_pitch": pkt["short_pitch"],
        "cover_text": pkt["cover_text"],
        "source_template": pkt["source_template"],
    }
    save_jobs_db(db)

    ranked_final = sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True)
    dash = render_dashboard(ranked_final)

    ev = rec["evaluation"]
    print(f"Added: {rec['title']} @ {rec['company']}")
    print(f"Verdict: {ev['verdict']} | Fit: {ev['fit_score']}/100 | Track: {ev['track']} | Cross-ATS: {pkt['ats_score']}/100")
    if ev["knockouts"]:
        print(f"Knockout Warnings: {ev['knockouts']}")
    print(f"Packet Folder: {pkt['packet_dir']}")
    print(f"Dashboard Updated: {dash}")
    return 0 if pkt["ats_score"] == 100 else 1


def cmd_prepare(top_n: int) -> int:
    db = load_jobs_db()
    ranked = sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True)
    cnt = 0
    for rec in ranked[:top_n]:
        pkt = generate_application_packet(rec)
        db["jobs"][rec["job_id"]]["packet"] = {
            "packet_dir": pkt["packet_dir"],
            "short_pitch": pkt["short_pitch"],
            "cover_text": pkt["cover_text"],
            "source_template": pkt["source_template"],
        }
        cnt += 1
    save_jobs_db(db)
    ranked_final = sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True)
    dash = render_dashboard(ranked_final)
    print(f"Prepared {cnt} application packets. Dashboard: {dash}")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Automated Job Search & Application Packet Copilot")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_scrape = sub.add_parser("scrape", help="Fetch fresh jobs from public APIs, rank them, and build packets")
    p_scrape.add_argument("--limit", type=int, default=35, help="Max jobs per API source category")
    p_scrape.add_argument("--prepare-top", type=int, default=8, help="Generate packets for top N non-knockout jobs")

    p_add = sub.add_parser("add", help="Add any JD URL + text manually, score it, and generate its application packet")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--company", required=True)
    p_add.add_argument("--url", required=True)
    p_add.add_argument("--location", default="India / Remote")
    p_add.add_argument("--jd", help="JD text inline")
    p_add.add_argument("--jd-file", help="Path to text file containing JD")
    p_add.add_argument("--status", default="NEW", choices=["NEW", "APPLIED", "INTERVIEW", "REJECTED"])

    p_prep = sub.add_parser("prepare", help="Build application packets for top N ranked jobs in DB")
    p_prep.add_argument("--top", type=int, default=10)

    p_pdf = sub.add_parser("verify-pdf", help="Verify a compiled CV PDF (pages, raw ATS text layer, layout holes, contacts)")
    p_pdf.add_argument("pdf", help="Path to compiled PDF (e.g. from Overleaf)")
    p_pdf.add_argument("--pages", type=int, default=1, help="Expected page count (default 1)")
    p_pdf.add_argument("--jd", help="Optional JD string or file path for PDF keyword match")

    sub.add_parser("dashboard", help="Regenerate job_copilot/dashboard.html from jobs_db.json")

    p_top = sub.add_parser("top10", help="Prepare & print the Top 10 eligible jobs prioritized for Delhi NCR / India / Remote")
    p_top.add_argument("--refresh", action="store_true", help="Re-scrape APIs before selecting top 10")

    p_mark = sub.add_parser("mark-applied", help="Mark a job_id as APPLIED so top10 skips it in future runs")
    p_mark.add_argument("job_id", help="10-char job_id from jobs_db.json")
    p_mark.add_argument("--status", default="APPLIED", choices=["NEW", "APPLIED", "INTERVIEW", "REJECTED"])

    p_sync = sub.add_parser("sync-applied", help="Import applied_sync.json exported from dashboard.html")
    p_sync.add_argument("sync_file", help="Path to applied_sync.json")

    sub.add_parser("init", help="Create profile_config.json from profile_config.example.json for custom users")

    args = parser.parse_args(argv)
    if args.cmd == "scrape":
        return cmd_scrape(args.limit, args.prepare_top)
    if args.cmd == "mark-applied":
        db = load_jobs_db()
        if args.job_id not in db["jobs"]:
            print(f"Job ID not found: {args.job_id}")
            return 1
        db["jobs"][args.job_id]["status"] = args.status
        save_jobs_db(db)
        render_dashboard(sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True))
        print(f"Marked {args.job_id} as {args.status}")
        return 0
    if args.cmd == "sync-applied":
        import json as _json
        sync_data = _json.loads(pathlib.Path(args.sync_file).read_text(encoding="utf-8"))
        db = load_jobs_db()
        updated = 0
        for jid, info in sync_data.items():
            if jid in db["jobs"] and isinstance(info, dict) and info.get("status"):
                db["jobs"][jid]["status"] = info["status"]
                updated += 1
        save_jobs_db(db)
        render_dashboard(sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True))
        print(f"Synced {updated} job statuses from {args.sync_file}")
        return 0
    if args.cmd == "top10":
        if args.refresh:
            scrape_all_sources(limit_per_source=35)
        db = load_jobs_db()
        eligible = [
            j for j in db["jobs"].values()
            if j["evaluation"]["verdict"] in ("APPLY_NOW", "STRETCH_FIT")
            and j.get("status", "NEW") not in ("APPLIED", "INTERVIEW", "REJECTED")
        ]
        eligible.sort(key=lambda x: (0 if x["evaluation"]["verdict"] == "APPLY_NOW" else 1, -x["evaluation"]["fit_score"]))
        top10 = eligible[:10]
        for rec in top10:
            pkt = generate_application_packet(rec)
            db["jobs"][rec["job_id"]]["packet"] = {
                "packet_dir": pkt["packet_dir"],
                "short_pitch": pkt["short_pitch"],
                "cover_text": pkt["cover_text"],
                "source_template": pkt["source_template"],
            }
        save_jobs_db(db)
        dash = render_dashboard(sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True))
        print(f"Top {len(top10)} Jobs Ready (Delhi NCR -> India -> Remote prioritized):")
        for idx, j in enumerate(top10, 1):
            ev = j["evaluation"]
            print(f"  {idx:2d}. [{ev['fit_score']}/100 | {ev['verdict']}] {j['title']} @ {j['company']} ({j['location']}) | CV: {ev['recommended_tex']} | Apply: {j['apply_url']}")
        print(f"\nDashboard: {dash}")
        return 0
    if args.cmd == "add":
        jd_txt = args.jd or ""
        if args.jd_file:
            jd_txt = pathlib.Path(args.jd_file).read_text(encoding="utf-8")
        return cmd_add(args.title, args.company, args.url, args.location, jd_txt, args.status)
    if args.cmd == "prepare":
        return cmd_prepare(args.top)
    if args.cmd == "verify-pdf":
        jd_txt = None
        if args.jd:
            jp = pathlib.Path(args.jd)
            jd_txt = jp.read_text(encoding="utf-8") if jp.exists() and jp.is_file() else args.jd
        rep = verify_compiled_pdf(pathlib.Path(args.pdf), expected_pages=args.pages, jd_text=jd_txt)
        print(f"PDF: {rep.pdf_path}")
        print(f"Pages: {rep.page_count} | Extractable Chars: {rep.extractable_chars} | Last Page Fill: {rep.fill_ratio_last_page:.0%} | Max Gap: {rep.max_internal_gap_pt}pt")
        if rep.jd_match_pct is not None:
            print(f"PDF JD Keyword Match: {rep.jd_match_pct}%")
        if rep.issues:
            print("Issues:")
            for iss in rep.issues:
                print(f"  - {iss}")
            return 1
        print("Status: PASSED (Clean ATS Text Layer & 1-Page Layout)")
        return 0
    if args.cmd == "dashboard":
        db = load_jobs_db()
        ranked = sorted(db["jobs"].values(), key=lambda x: x["evaluation"]["fit_score"], reverse=True)
        dash = render_dashboard(ranked)
        print(f"Dashboard updated: {dash}")
        return 0
    if args.cmd == "init":
        base = pathlib.Path(__file__).resolve().parent
        src = base / "profile_config.example.json"
        dst = base / "profile_config.json"
        if dst.exists():
            print(f"Already exists: {dst}")
            return 0
        dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"Created {dst} — edit your name, skills, projects, and preferred LLM provider.")
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())

"""Command-line interface for BulletDB."""

import argparse
import json
import sys

from .db import BulletDB


def _fmt_row(b, idx=None) -> str:
    bc_g1 = f"{b.bc_g1:.3f}" if b.bc_g1 is not None else "  N/A"
    bc_g7 = f"{b.bc_g7:.3f}" if b.bc_g7 is not None else "  N/A"
    prefix = f"{idx:>4}. " if idx is not None else ""
    notes = f"  [{b.notes}]" if b.notes else ""
    return (
        f"{prefix}{b.manufacturer:<20} {b.name:<28} {b.caliber:<8}"
        f" {b.weight_gr:>6}gr  G1={bc_g1}  G7={bc_g7}  ({b.type}){notes}"
    )


def _header() -> str:
    return (
        f"{'#':>5}  {'Manufacturer':<20} {'Name':<28} {'Caliber':<8}"
        f" {'Weight':>9}  {'G1 BC':>8}  {'G7 BC':>8}  Type"
    )


def cmd_search(args) -> None:
    db = BulletDB()
    results = db.search(
        manufacturer=args.manufacturer,
        caliber=args.caliber,
        min_weight_gr=args.min_weight,
        max_weight_gr=args.max_weight,
        bullet_type=args.type,
        min_bc_g1=args.min_bc_g1,
        max_bc_g1=args.max_bc_g1,
        min_bc_g7=args.min_bc_g7,
        max_bc_g7=args.max_bc_g7,
        query=args.query,
    )

    if not results:
        print("No bullets matched your criteria.")
        return

    if args.json:
        print(json.dumps([b.as_dict() for b in results], indent=2))
        return

    print(_header())
    print("-" * 100)
    for i, b in enumerate(results, 1):
        print(_fmt_row(b, i))
    print(f"\n{len(results)} result(s) found.")


def cmd_get(args) -> None:
    db = BulletDB()
    b = db.get(args.id)
    if b is None:
        print(f"No bullet with id={args.id}")
        sys.exit(1)
    if args.json:
        print(json.dumps(b.as_dict(), indent=2))
        return
    print(_header())
    print("-" * 100)
    print(_fmt_row(b))
    if b.notes:
        print(f"\nNotes: {b.notes}")


def cmd_top(args) -> None:
    db = BulletDB()
    results = db.top_bc(caliber=args.caliber, model=args.model, n=args.n)
    if not results:
        print("No results.")
        return
    if args.json:
        print(json.dumps([b.as_dict() for b in results], indent=2))
        return
    model_label = args.model.upper()
    title = f"Top {len(results)} by {model_label} BC"
    if args.caliber:
        title += f" ({args.caliber})"
    print(title)
    print(_header())
    print("-" * 100)
    for i, b in enumerate(results, 1):
        print(_fmt_row(b, i))


def cmd_list(args) -> None:
    db = BulletDB()
    if args.calibers:
        for c in db.calibers:
            print(c)
    elif args.manufacturers:
        for m in db.manufacturers:
            print(m)
    else:
        print(f"Total bullets in database: {len(db.bullets)}")
        print(f"Manufacturers ({len(db.manufacturers)}): {', '.join(db.manufacturers)}")
        print(f"Calibers ({len(db.calibers)}): {', '.join(db.calibers)}")
        print(f"Database version: {db.version}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bulletdb",
        description="Ballistic coefficient database – search bullets by caliber, BC, manufacturer, and more.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # --- search ---
    s = sub.add_parser("search", help="Search bullets by various filters")
    s.add_argument("-m", "--manufacturer", metavar="NAME",
                   help="Manufacturer name (partial, case-insensitive)")
    s.add_argument("-c", "--caliber", metavar="CAL",
                   help="Caliber string, e.g. '.308', '6.5mm'")
    s.add_argument("--min-weight", type=float, metavar="GR",
                   help="Minimum bullet weight in grains")
    s.add_argument("--max-weight", type=float, metavar="GR",
                   help="Maximum bullet weight in grains")
    s.add_argument("-t", "--type", metavar="TYPE",
                   help="Bullet type (partial, e.g. 'HPBT', 'ELD', 'VLD')")
    s.add_argument("--min-bc-g1", type=float, metavar="BC",
                   help="Minimum G1 ballistic coefficient")
    s.add_argument("--max-bc-g1", type=float, metavar="BC",
                   help="Maximum G1 ballistic coefficient")
    s.add_argument("--min-bc-g7", type=float, metavar="BC",
                   help="Minimum G7 ballistic coefficient")
    s.add_argument("--max-bc-g7", type=float, metavar="BC",
                   help="Maximum G7 ballistic coefficient")
    s.add_argument("-q", "--query", metavar="TEXT",
                   help="Free-text search across all text fields")
    s.add_argument("--json", action="store_true", help="Output as JSON")
    s.set_defaults(func=cmd_search)

    # --- get ---
    g = sub.add_parser("get", help="Look up a bullet by its numeric ID")
    g.add_argument("id", type=int, help="Bullet ID")
    g.add_argument("--json", action="store_true", help="Output as JSON")
    g.set_defaults(func=cmd_get)

    # --- top ---
    t = sub.add_parser("top", help="Show bullets with the highest BC")
    t.add_argument("-c", "--caliber", metavar="CAL",
                   help="Optional caliber filter")
    t.add_argument("--model", choices=["g1", "g7"], default="g1",
                   help="Drag model to rank by (default: g1)")
    t.add_argument("-n", type=int, default=10, metavar="N",
                   help="Number of results (default: 10)")
    t.add_argument("--json", action="store_true", help="Output as JSON")
    t.set_defaults(func=cmd_top)

    # --- list ---
    l = sub.add_parser("list", help="List summary info, manufacturers, or calibers")
    l.add_argument("--calibers", action="store_true", help="List all calibers")
    l.add_argument("--manufacturers", action="store_true", help="List all manufacturers")
    l.set_defaults(func=cmd_list)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

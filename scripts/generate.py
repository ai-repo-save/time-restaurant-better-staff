#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///

import argparse
import csv
import json
import sys
from configparser import ConfigParser
from fractions import Fraction
from math import ceil
from pathlib import Path

from reference_layout import paths

ROOT = Path(__file__).resolve().parents[1]
STOVES = 4


def read_tab(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(
            csv.DictReader(
                (row for row in source if not row.startswith("#")), delimiter="\t"
            )
        )


def scenarios(settings: Path):
    kitchen = next(
        row for row in read_tab(settings / "SubArea.tab") if row["eType"] == "Kitchen"
    )
    basic, extra = (json.loads(kitchen[f"LevelData_{tier}"]) for tier in (1, 2))
    kitchens = (
        ("basic", basic["nUnlockPlayerLevel"], basic["nHeight"]),
        ("expanded", extra["nUnlockPlayerLevel"], extra["nOffsetY"] + extra["nHeight"]),
    )
    for row in read_tab(settings / "RestaurantLayout.tab"):
        width, height = map(int, row["size"].split(","))
        layouts = (
            (("open", False), ("decorated", True))
            if (width, height) == (17, 17)
            else (("open", False),)
        )
        yield (
            int(row["level"]),
            f"{width}x{height}",
            [
                (f"{layout}-{name}", unlock, paths(width, height, counter, decorated))
                for layout, decorated in layouts
                for name, unlock, counter in kitchens
            ],
        )


def build_profiles(settings: Path, output: Path) -> None:
    dishes = [
        (int(row["nUnlockLevel"]), int(row["nExp"]), Fraction(row["fCookTime"]))
        for row in read_tab(settings / "Dish.tab")
        if row["nDishFamilyID"] == "1"
        and int(row["nDishID"]) < 1000
        and row["bEnable"] == row["bShowInMenu"] == "1"
    ]
    rules = ConfigParser(inline_comment_prefixes=(";",))
    with (settings / "GameRuleConstData.ini").open(encoding="utf-8-sig") as source:
        rules.read_file(source)
    eat = Fraction(rules["Business"]["fEatTimeSec"])
    halls = list(scenarios(settings))
    levels = read_tab(settings / "PlayerLevel.tab")
    output.mkdir(parents=True, exist_ok=True)
    cap = 0
    with (
        (output / "profiles.tsv").open("w", encoding="utf-8", newline="") as profiles,
        (output / "PlayerLevel.tab").open("w", encoding="utf-8", newline="") as patch,
    ):
        profile = csv.writer(profiles, delimiter="\t", lineterminator="\n")
        profile.writerow(
            (
                "level",
                "hall",
                "scenario",
                "stock_cap",
                "mod_cap",
                "arrivals_per_hour",
                "cook_seconds",
                "seats",
                "entrance_nodes",
                "pickup_nodes",
                "seat_capacity_per_hour",
                "stove_capacity_per_hour",
                "target_per_hour",
                "bottleneck",
                "chefs",
                "waiters",
                "hires",
            )
        )
        patch.write("nLevel\tnMaxEmployee\n")
        for row in levels:
            level = int(row["nLevel"])
            stock = int(row["nMaxEmployee"])
            demand = Fraction(row["fCustomerSpeed"])
            _, _, cook = max(dish for dish in dishes if dish[0] <= level)
            _, size, variants = max(hall for hall in halls if hall[0] <= level)
            samples = []
            cap = max(stock, cap)
            for name, unlock, layout in variants:
                if level < unlock:
                    continue
                seats, entrance, pickup = (
                    layout.seats,
                    layout.entrance_nodes,
                    layout.pickup_nodes,
                )
                seat_rate = (
                    3600
                    * seats
                    / (
                        Fraction(7, 10) * entrance
                        + cook
                        + eat
                        + Fraction(21, 10) * pickup
                        + 2
                    )
                )
                stove_rate = 3600 * STOVES / cook
                target, bottleneck = min(
                    (demand, "arrivals"), (seat_rate, "seats"), (stove_rate, "stoves")
                )
                chefs = ceil(target * cook / 3600)
                waiters = ceil(target * (Fraction(28, 10) * pickup + 2) / 3600)
                hires = chefs + waiters - 2
                cap = max(hires, cap)
                samples.append(
                    (
                        name,
                        float(demand),
                        float(cook),
                        seats,
                        entrance,
                        pickup,
                        round(float(seat_rate), 3),
                        round(float(stove_rate), 3),
                        round(float(target), 3),
                        bottleneck,
                        chefs,
                        waiters,
                        hires,
                    )
                )
            for name, *sample in samples:
                profile.writerow((level, size, name, stock, cap, *sample))
            if cap != stock:
                patch.write(f"official:{level}\t{cap}\n")
    print(
        f"Generated {len(levels)} level profiles and sparse override in {output}",
        file=sys.stderr,
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Recompute BetterStaff from the stock Settings directory."
    )
    parser.add_argument(
        "--settings",
        type=Path,
        required=True,
        help="Path to the game's stock Settings directory",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "cache" / "profiles",
        help="Output directory",
    )
    args = parser.parse_args()
    build_profiles(args.settings, args.output)


if __name__ == "__main__":
    main()

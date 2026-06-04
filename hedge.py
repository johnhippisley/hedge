#!/usr/bin/env python3

import argparse
import readline

HIGHLIGHT = "\033[1;30;43m"
GREEN_HIGHLIGHT = "\033[1;37;42m"
RESET = "\033[0m"

def american_to_decimal(odds: int | float) -> float:
    if odds == 0:
        raise ValueError("American odds cannot be 0.")
    return 1 + odds / 100 if odds > 0 else 1 + 100 / abs(odds)

def american_implied_probability(odds: int | float) -> float:
    if odds == 0:
        raise ValueError("American odds cannot be 0.")
    return 100 / (odds + 100) if odds > 0 else abs(odds) / (abs(odds) + 100)

def calculate_bonus_hedge(
    bonus_amount: float,
    bonus_decimal_odds: float,
    hedge_decimal_odds: float,
) -> dict[str, float]:
    bonus_profit_if_win = bonus_amount * (bonus_decimal_odds - 1)
    hedge_amount = bonus_profit_if_win / hedge_decimal_odds
    locked_profit = bonus_profit_if_win - hedge_amount

    return {
        "bonus_amount": bonus_amount,
        "bonus_decimal_odds": bonus_decimal_odds,
        "hedge_decimal_odds": hedge_decimal_odds,
        "bonus_profit_if_win": bonus_profit_if_win,
        "hedge_amount": hedge_amount,
        "locked_profit": locked_profit,
    }

def calculate_bonus_hedge_american(
    bonus_amount: float,
    bonus_american_odds: int,
    hedge_american_odds: int,
) -> dict[str, float]:
    result = calculate_bonus_hedge(
        bonus_amount,
        american_to_decimal(bonus_american_odds),
        american_to_decimal(hedge_american_odds),
    )

    result["bonus_american_odds"] = bonus_american_odds
    result["hedge_american_odds"] = hedge_american_odds
    result["conversion_pct"] = result["locked_profit"] / result["bonus_amount"] * 100

    return result

def print_result(result: dict[str, float]) -> None:
    bonus_win_prob = american_implied_probability(result["bonus_american_odds"])
    hedge_win_prob = american_implied_probability(result["hedge_american_odds"])

    hedge_profit_if_win = result["hedge_amount"] * (
        result["hedge_decimal_odds"] - 1
    )

    print()
    print(
        f"Bonus odds: {result['bonus_decimal_odds']:.4f} "
        f"({result['bonus_american_odds']:+d} American)"
    )
    print(
        f"Hedge odds: {result['hedge_decimal_odds']:.4f} "
        f"({result['hedge_american_odds']:+d} American)"
    )
    print(
        f"Bonus profit: ${result['bonus_profit_if_win']:.2f} "
        f"({bonus_win_prob:.2%} win probability)"
    )
    print(
        f"Hedge profit: ${hedge_profit_if_win:.2f} "
        f"({hedge_win_prob:.2%} win probability)"
    )
    print()
    print(f"{HIGHLIGHT}Required Hedge: ${result['hedge_amount']:.2f}{RESET}")
    print(
        f"{HIGHLIGHT}Locked Profit: "
        f"${result['locked_profit']:.2f} "
        f"({result['conversion_pct']:.2f}% of bonus bet){RESET}"
    )

def read_p(prompt: str, prefill: str = "") -> str:
    readline.set_startup_hook(lambda: readline.insert_text(prefill))
    try:
        return input(prompt)
    finally:
        readline.set_startup_hook(None)

def print_rankings(entries: list[dict[str, float]]) -> None:
    if not entries:
        print("\nNo bets entered.")
        return

    ranked = sorted(entries, key=lambda x: x["conversion_pct"], reverse=True)
    best = ranked[0]

    rows = []
    for i, result in enumerate(ranked, start=1):
        rows.append({
            "rank": f"{i}.",
            "note": result["note"],
            "bonus": f"{result['bonus_american_odds']:+d}",
            "hedge": f"{result['hedge_american_odds']:+d}",
            "required": f"${result['hedge_amount']:.2f}",
            "profit": f"${result['locked_profit']:.2f}",
            "pct": f"{result['conversion_pct']:.2f}%",
            "is_best": result is best,
        })

    widths = {
        key: max(len(row[key]) for row in rows)
        for key in ["rank", "note", "bonus", "hedge", "required", "profit", "pct"]
    }

    print("\n=== Ranked Bets by Conversion % ===")

    for row in rows:
        line = (
            f"{row['rank']:>{widths['rank']}} "
            f"{row['note']:<{widths['note']}} | "
            f"Bonus {row['bonus']:>{widths['bonus']}} | "
            f"Hedge {row['hedge']:>{widths['hedge']}} | "
            f"Required Hedge {row['required']:>{widths['required']}} | "
            f"Locked Profit {row['profit']:>{widths['profit']}} | "
            f"{row['pct']:>{widths['pct']}}"
        )

        if row["is_best"]:
            print(f"{GREEN_HIGHLIGHT}{line}{RESET}")
        else:
            print(line)

def cycle_mode(default_bonus: float | None = None) -> None:
    entries = []

    while True:
        print()
        note = input("Bet note/name (Enter to rank and quit): ").strip()

        if note == "":
            print_rankings(entries)
            return

        bonus_amount = default_bonus
        if bonus_amount is None:
            bonus_amount = float(input("Bonus bet amount ($): "))

        bonus_odds = int(read_p("Bonus bet American odds: ", "+"))
        hedge_odds = int(read_p("Hedge American odds: ", "-"))

        result = calculate_bonus_hedge_american(
            bonus_amount,
            bonus_odds,
            hedge_odds,
        )

        result["note"] = note
        entries.append(result)

        print_result(result)

def single_mode(args: argparse.Namespace) -> None:
    bonus_amount = args.bonus
    bonus_odds = args.bonus_odds
    hedge_odds = args.hedge_odds

    if bonus_amount is None:
        bonus_amount = float(input("Bonus bet amount ($): "))

    if bonus_odds is None:
        bonus_odds = int(read_p("Bonus bet American odds: ", "+"))

    if hedge_odds is None:
        hedge_odds = int(read_p("Hedge American odds: ", "-"))

    result = calculate_bonus_hedge_american(
        bonus_amount,
        bonus_odds,
        hedge_odds,
    )

    print_result(result)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Bonus bet hedging calculator."
    )

    parser.add_argument(
        "--bonus", "-b",
        type=float,
        help="Bonus bet amount",
    )

    parser.add_argument(
        "--bonus-odds", "-o",
        type=int,
        help="Bonus bet odds (American)",
    )

    parser.add_argument(
        "--hedge-odds", "-O",
        type=int,
        help="Hedge odds (American)",
    )

    parser.add_argument(
        "--single", "-s",
        action="store_true",
        help="Single-bet mode",
    )

    args = parser.parse_args()

    if args.single:
        single_mode(args)
    else:
        cycle_mode(default_bonus=args.bonus)

if __name__ == "__main__":
    main()
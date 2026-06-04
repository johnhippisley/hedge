# Bonus Bet Hedge Calculator

A simple calculator for converting sportsbook bonus bets into guaranteed cash.

## Features

- Calculates required hedge
- Calculates locked profit
- Interactive CLI mode
- Multi-bet ranking mode
- Web interface

---

## Installation

Create a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install streamlit
```

---

## Command Line Usage

### Multi-bet mode (default)

```bash
python3 hedge.py -b 25
```

Enter opportunities one at a time.

Press Enter at the bet name prompt to rank all entered bets by conversion percentage.

### Single-bet mode

```bash
python3 hedge.py -s
```

Or provide values directly:

```bash
python3 hedge.py -s -b 25 -o 225 -O -270
```

---

## Web App

Launch the Streamlit interface:

```bash
streamlit run app.py
```

Then open:

```text
http://localhost:8501
```

---

## Example

Input:

```text
Bonus Bet: $25
Bonus Odds: +225
Hedge Odds: -270
```

Output:

```text
Required Hedge: $41.05
Locked Profit: $15.20
Conversion Rate: 60.81%
```

---

## Disclaimer

This software is provided for educational purposes only. Users are responsible for complying with all sportsbook terms, promotional rules, and applicable laws.

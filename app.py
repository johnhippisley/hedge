import streamlit as st

from hedge import calculate_bonus_hedge_american, american_implied_probability

st.set_page_config(
    page_title="Bonus Bet Hedge Calculator",
    layout="centered",
)

st.title("Bonus Bet Hedge Calculator")

bonus = st.number_input(
    "Bonus bet amount",
    min_value=0.01,
    value=25.0,
    step=1.0,
)

bonus_odds = st.number_input(
    "Bonus bet odds (American)",
    value=200,
    step=5,
)

hedge_odds = st.number_input(
    "Hedge odds (American)",
    value=-140,
    step=5,
)

if bonus_odds == 0 or hedge_odds == 0:
    st.error("American odds cannot be 0.")
    st.stop()

result = calculate_bonus_hedge_american(
    bonus,
    int(bonus_odds),
    int(hedge_odds),
)

bonus_win_prob = american_implied_probability(int(bonus_odds))
hedge_win_prob = american_implied_probability(int(hedge_odds))

hedge_profit_if_win = result["hedge_amount"] * (
    result["hedge_decimal_odds"] - 1
)

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.metric(
        "Required Hedge",
        f"${result['hedge_amount']:.2f}",
    )

with col2:
    st.metric(
        "Locked Profit",
        f"${result['locked_profit']:.2f}",
        f"{result['conversion_pct']:.2f}% of bonus bet",
    )

st.divider()

st.subheader("Details")

st.write(
    f"**Bonus profit:** ${result['bonus_profit_if_win']:.2f} "
    f"({bonus_win_prob:.2%} implied win probability)"
)

st.write(
    f"**Hedge profit:** ${hedge_profit_if_win:.2f} "
    f"({hedge_win_prob:.2%} implied win probability)"
)

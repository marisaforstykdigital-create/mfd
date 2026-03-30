"""
Generates plain-language recommendations for each campaign
based on its weekly performance metrics.
"""

# Thresholds — adjust these to match your industry benchmarks
CTR_LOW = 1.0          # below 1% CTR is poor
CPC_HIGH = 3.00        # above $3.00 CPC is expensive
CPM_HIGH = 15.00       # above $15.00 CPM is expensive
MIN_SPEND = 5.00       # campaigns below this are too small to assess
ROAS_LOW = 2.0         # return on ad spend below 2x is weak


def get_recommendations(campaign: dict) -> list[str]:
    """Returns a list of recommendation strings for a single campaign."""
    recs = []
    spend = campaign["spend"]
    ctr = campaign["ctr"]
    cpc = campaign["cpc"]
    cpm = campaign["cpm"]
    conversions = campaign["conversions"]
    conversion_value = campaign["conversion_value"]

    if spend < MIN_SPEND:
        recs.append("Spend is too low to draw conclusions — let it run longer or increase the budget.")
        return recs

    # CTR
    if ctr < CTR_LOW:
        recs.append(
            f"CTR is low ({ctr:.2f}%). Refresh your ad creative or copy to improve relevance."
        )
    elif ctr >= CTR_LOW * 2:
        recs.append(
            f"CTR is strong ({ctr:.2f}%). Consider duplicating this campaign with a larger budget."
        )

    # CPC
    if cpc is not None:
        if cpc > CPC_HIGH:
            recs.append(
                f"CPC is high (${cpc:.2f}). Narrow your audience targeting or test new creatives to lower cost per click."
            )

    # CPM
    if cpm > CPM_HIGH:
        recs.append(
            f"CPM is high (${cpm:.2f}). Your audience may be oversaturated — try expanding or refreshing it."
        )

    # Conversions / ROAS
    if conversions == 0 and spend >= 50:
        recs.append(
            "No purchases recorded despite significant spend. Review your landing page and conversion tracking setup."
        )
    elif conversions > 0:
        roas = conversion_value / spend if spend > 0 else 0
        if roas < ROAS_LOW:
            recs.append(
                f"ROAS is low ({roas:.2f}x). Focus on higher-intent audiences or improve your offer/landing page."
            )
        else:
            recs.append(
                f"ROAS is healthy ({roas:.2f}x). This campaign is performing well — consider scaling the budget."
            )

    if not recs:
        recs.append("Performance looks solid. No major changes needed this week.")

    return recs

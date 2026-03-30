"""
Fetches campaign metrics from the Facebook Marketing API
for the past 7 days.
"""

import os
from datetime import date, timedelta
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.adobjects.adsinsights import AdsInsights


def init_api():
    FacebookAdsApi.init(
        app_id=os.environ["FB_APP_ID"],
        app_secret=os.environ["FB_APP_SECRET"],
        access_token=os.environ["FB_ACCESS_TOKEN"],
    )


def fetch_campaign_metrics(ad_account_id: str) -> list[dict]:
    """
    Returns a list of campaign metric dicts for the last 7 days.
    Each dict contains: campaign_name, spend, impressions, clicks,
    ctr, cpc, cpm, conversions, conversion_value.
    """
    today = date.today()
    seven_days_ago = today - timedelta(days=7)

    account = AdAccount(ad_account_id)

    fields = [
        AdsInsights.Field.campaign_name,
        AdsInsights.Field.spend,
        AdsInsights.Field.impressions,
        AdsInsights.Field.clicks,
        AdsInsights.Field.ctr,
        AdsInsights.Field.cpc,
        AdsInsights.Field.cpm,
        AdsInsights.Field.actions,
        AdsInsights.Field.action_values,
    ]

    params = {
        "level": "campaign",
        "time_range": {
            "since": seven_days_ago.isoformat(),
            "until": today.isoformat(),
        },
        "time_increment": "all_days",
    }

    insights = account.get_insights(fields=fields, params=params)

    campaigns = []
    for row in insights:
        conversions = _sum_action(row.get("actions", []), "purchase")
        conversion_value = _sum_action(row.get("action_values", []), "purchase")

        campaigns.append({
            "campaign_name": row.get("campaign_name", "Unknown"),
            "spend": float(row.get("spend", 0)),
            "impressions": int(row.get("impressions", 0)),
            "clicks": int(row.get("clicks", 0)),
            "ctr": float(row.get("ctr", 0)),
            "cpc": float(row.get("cpc", 0)) if row.get("cpc") else None,
            "cpm": float(row.get("cpm", 0)),
            "conversions": conversions,
            "conversion_value": conversion_value,
            "date_from": seven_days_ago.isoformat(),
            "date_to": today.isoformat(),
        })

    return campaigns


def _sum_action(actions: list, action_type: str) -> float:
    """Sums a specific action type from the actions array."""
    return sum(
        float(a.get("value", 0))
        for a in actions
        if a.get("action_type") == action_type
    )

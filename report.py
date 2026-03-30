"""
Main entry point. Run this script weekly to see your Facebook Ads
performance report and recommendations in the terminal.

Usage:
    python report.py
"""

import os
from dotenv import load_dotenv
from fetch_metrics import init_api, fetch_campaign_metrics
from recommendations import get_recommendations

DIVIDER = "=" * 60
SECTION = "-" * 60


def print_report(campaigns: list[dict]):
    if not campaigns:
        print("No campaign data found for the last 7 days.")
        return

    date_from = campaigns[0]["date_from"]
    date_to = campaigns[0]["date_to"]

    print(f"\n{DIVIDER}")
    print(f"  FACEBOOK ADS WEEKLY REPORT")
    print(f"  {date_from}  →  {date_to}")
    print(DIVIDER)

    total_spend = sum(c["spend"] for c in campaigns)
    total_impressions = sum(c["impressions"] for c in campaigns)
    total_clicks = sum(c["clicks"] for c in campaigns)
    total_conversions = sum(c["conversions"] for c in campaigns)
    total_conv_value = sum(c["conversion_value"] for c in campaigns)
    overall_ctr = (total_clicks / total_impressions * 100) if total_impressions else 0
    overall_roas = (total_conv_value / total_spend) if total_spend else 0

    print("\nOVERALL SUMMARY")
    print(SECTION)
    print(f"  Total Spend:        ${total_spend:,.2f}")
    print(f"  Total Impressions:  {total_impressions:,}")
    print(f"  Total Clicks:       {total_clicks:,}")
    print(f"  Overall CTR:        {overall_ctr:.2f}%")
    print(f"  Total Conversions:  {total_conversions:.0f}")
    if total_conversions > 0:
        print(f"  Overall ROAS:       {overall_roas:.2f}x")

    for i, campaign in enumerate(campaigns, start=1):
        print(f"\n{SECTION}")
        print(f"  [{i}] {campaign['campaign_name']}")
        print(SECTION)
        print(f"  Spend:        ${campaign['spend']:,.2f}")
        print(f"  Impressions:  {campaign['impressions']:,}")
        print(f"  Clicks:       {campaign['clicks']:,}")
        print(f"  CTR:          {campaign['ctr']:.2f}%")
        if campaign["cpc"] is not None:
            print(f"  CPC:          ${campaign['cpc']:.2f}")
        print(f"  CPM:          ${campaign['cpm']:.2f}")
        if campaign["conversions"] > 0:
            print(f"  Conversions:  {campaign['conversions']:.0f}")
            print(f"  Conv. Value:  ${campaign['conversion_value']:,.2f}")

        print("\n  RECOMMENDATIONS:")
        recs = get_recommendations(campaign)
        for rec in recs:
            print(f"  • {rec}")

    print(f"\n{DIVIDER}\n")


def main():
    load_dotenv()

    required = ["FB_APP_ID", "FB_APP_SECRET", "FB_ACCESS_TOKEN", "FB_AD_ACCOUNT_ID"]
    missing = [k for k in required if not os.environ.get(k)]
    if missing:
        print(f"Error: Missing required environment variables: {', '.join(missing)}")
        print("Copy .env.example to .env and fill in your credentials.")
        return

    print("Connecting to Facebook Marketing API...")
    init_api()

    ad_account_id = os.environ["FB_AD_ACCOUNT_ID"]
    print(f"Fetching campaign data for account {ad_account_id}...")

    campaigns = fetch_campaign_metrics(ad_account_id)
    print_report(campaigns)


if __name__ == "__main__":
    main()

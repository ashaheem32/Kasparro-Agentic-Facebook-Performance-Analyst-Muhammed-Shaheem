# Data Directory

## Dataset Description

This directory contains Facebook Ads performance data for an eCommerce campaign.

### File Structure

```
data/
├── raw/
│   └── facebook_ads_synthetic.csv    # Full synthetic dataset
└── sample_fb_ads.csv                  # Small sample for quick testing (optional)
```

### Dataset Schema

The CSV file contains the following columns:

| Column | Type | Description |
|--------|------|-------------|
| `date` | Date | Date of ad performance (YYYY-MM-DD) |
| `campaign_name` | String | Campaign identifier |
| `adset_name` | String | Ad set identifier within campaign |
| `spend` | Float | Amount spent on ads (USD) |
| `impressions` | Integer | Number of times ad was shown |
| `clicks` | Integer | Number of clicks on ad |
| `ctr` | Float | Click-through rate (clicks/impressions) |
| `purchases` | Integer | Number of purchases attributed to ad |
| `revenue` | Float | Revenue generated from purchases (USD) |
| `roas` | Float | Return on ad spend (revenue/spend) |
| `creative_type` | String | Type of creative (image_text, video_15s, carousel, etc.) |
| `creative_message` | String | Headline or primary text of the ad creative |
| `audience_type` | String | Audience segment (broad_interest, retarget_30d, lookalike, etc.) |
| `platform` | String | Platform where ad was shown (facebook, instagram) |
| `country` | String | Country code (US, CA, etc.) |

### Sample Data

The full dataset contains:
- Date range: 2025-10-20 to 2025-11-10
- Campaigns: Holiday Launch, Retarget - DPA, Prospect
- Creative types: image_text, video_15s, carousel
- Audience types: broad_interest, retarget_30d

### Usage

The system automatically selects the dataset based on the `use_sample_data` flag in `config/config.yaml`:

```yaml
data:
  use_sample_data: true           # Use sample data for testing
  full_csv_path: "data/raw/facebook_ads_synthetic.csv"
  sample_csv_path: "data/sample_fb_ads.csv"
```

### Data Requirements

For the analysis to work properly:
1. **Required columns**: All 15 columns listed above must be present
2. **Date format**: Dates must be in YYYY-MM-DD format
3. **Numeric values**: spend, impressions, clicks, ctr, purchases, revenue, roas must be numeric
4. **No missing values**: Critical columns (date, campaign_name, spend, impressions) should not have nulls

### Creating Your Own Dataset

To use your own Facebook Ads data:

1. Export data from Facebook Ads Manager with the required columns
2. Ensure column names match exactly (case-sensitive)
3. Place the file at `data/raw/facebook_ads_synthetic.csv`
4. Update config.yaml if needed
5. Run: `python src/run.py "Your query"`

### Privacy & Security

- This is synthetic data for demonstration purposes
- Never commit real advertising data to version control
- Add `data/raw/*.csv` to `.gitignore` if using real data
- Ensure compliance with data privacy regulations (GDPR, CCPA, etc.)

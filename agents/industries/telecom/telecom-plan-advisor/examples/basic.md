# Telecom Plan Advisor — Basic Example

This example compares two hypothetical prepaid plans against a customer's monthly usage and monthly-equivalent spending budget.

## Input

Save the following JSON as `plan-input.json`:

```json
{
  "customer": {
    "monthly_data_gb": 2,
    "monthly_voice_minutes": 300,
    "monthly_sms": 50,
    "budget": 400,
    "currency": "INR",
    "preferred_validity_days": 28,
    "requires_5g": false
  },
  "plans": [
    {
      "plan_id": "BASIC-199",
      "name": "Basic Saver",
      "price": 199,
      "validity_days": 28,
      "data_gb": 2,
      "voice_minutes": 300,
      "sms": 50,
      "supports_5g": false,
      "unlimited_voice": false
    },
    {
      "plan_id": "PLUS-349",
      "name": "Plus Value",
      "price": 349,
      "validity_days": 28,
      "data_gb": 5,
      "voice_minutes": 600,
      "sms": 100,
      "supports_5g": true,
      "unlimited_voice": false
    }
  ]
}
```

These plans are illustrative test data, not current carrier offers.

## Run

```bash
afe run telecom/telecom-plan-advisor --input plan-input.json
```

## Expected behavior

The advisor should:
- Calculate each plan's monthly equivalent cost as price * 30 / validity_days and exclude plans whose monthly equivalent cost exceeds the customer's monthly budget. The upfront price may be higher than the monthly budget.
- Compare each eligible plan's allowances with estimated usage.
- Rank suitable plans by score and then lower monthly equivalent cost.
- Return the best plan ID and explain any limitations.

Run the evaluation suite with:

```bash
afe test telecom/telecom-plan-advisor
```
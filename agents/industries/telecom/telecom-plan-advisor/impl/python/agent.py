"""Reference implementation for telecom/telecom-plan-advisor."""

from __future__ import annotations

from typing import Any

from agents_for_everything.runner import (
    AgentExecutionHelper,
    BaseAgentImplementation,
)


def evaluate_plan(
    customer: dict[str, Any],
    plan: dict[str, Any],
) -> dict[str, Any]:
    """Evaluate a telecom plan against customer requirements."""

    reasons: list[str] = []
    limitations: list[str] = []
    unmet: list[str] = []

    budget = float(customer["budget"])
    price = float(plan["price"])
    validity = int(plan["validity_days"])

    if validity <= 0:
        raise ValueError("Plan validity_days must be greater than zero.")

    monthly_cost = price * 30.0 / validity

    if monthly_cost > budget:
        return {
            "eligible": False,
            "score": 0.0,
            "reasons": [],
            "limitations": [
                f"Monthly equivalent cost {monthly_cost:.2f} exceeds "
                f"the monthly budget of {budget:g}."
            ],
            "unmet": ["budget"],
            "monthly_cost": monthly_cost,
        }

    usage_factor = validity / 30.0

    required_data = float(customer["monthly_data_gb"]) * usage_factor
    required_voice = float(customer["monthly_voice_minutes"]) * usage_factor
    required_sms = int(customer["monthly_sms"]) * usage_factor

    data = float(plan["data_gb"])
    voice = float(plan["voice_minutes"])
    sms = int(plan["sms"])

    score = 20.0
    reasons.append(
        f"Monthly equivalent cost {monthly_cost:.2f} is within "
        f"the monthly budget of {budget:g}."
    )

    if required_data == 0 or data >= required_data:
        score += 30
        reasons.append("The data allowance meets the estimated requirement.")
    else:
        score += 30 * data / required_data
        limitations.append(
            f"Data allowance ({data:g} GB) is below the estimated "
            f"requirement ({required_data:.2f} GB)."
        )
        unmet.append("data")

    if plan.get("unlimited_voice", False) or voice >= required_voice:
        score += 20
        reasons.append("Voice allowance meets the estimated requirement.")
    elif required_voice > 0:
        score += 20 * voice / required_voice
        limitations.append(
            f"Voice allowance ({voice:g} minutes) is below the "
            f"estimated requirement ({required_voice:.2f} minutes)."
        )
        unmet.append("voice")

    if sms >= required_sms:
        score += 10
        reasons.append("SMS allowance meets the estimated requirement.")
    elif required_sms > 0:
        score += 10 * sms / required_sms
        limitations.append(
            f"SMS allowance ({sms}) is below the estimated "
            f"requirement ({required_sms:.2f})."
        )
        unmet.append("sms")

    preferred_validity = customer.get("preferred_validity_days")
    if preferred_validity is None or validity >= preferred_validity:
        score += 10
        reasons.append(f"Plan validity is {validity} days.")
    else:
        limitations.append(
            f"Plan validity ({validity} days) is shorter than the "
            f"preferred {preferred_validity} days."
        )
        unmet.append("validity")

    requires_5g = bool(customer.get("requires_5g", False))
    supports_5g = bool(plan.get("supports_5g", False))

    if requires_5g and not supports_5g:
        limitations.append("The plan does not support the required 5G.")
        unmet.append("5g")
    else:
        score += 10
        reasons.append(
            "The plan supports 5G."
            if requires_5g
            else "No 5G requirement was specified."
        )

    return {
        "eligible": not (requires_5g and not supports_5g),
        "score": round(score, 2),
        "reasons": reasons,
        "limitations": limitations,
        "unmet": unmet,
        "monthly_cost": monthly_cost,
    }


class AgentImpl(BaseAgentImplementation):
    def run(
        self,
        input_data: dict[str, Any],
        runner: AgentExecutionHelper,
    ) -> dict[str, Any]:

        customer = input_data["customer"]
        plans = input_data["plans"]

        evaluated: list[dict[str, Any]] = []
        all_unmet: set[str] = set()

        for plan in plans:
            evaluation = evaluate_plan(customer, plan)
            all_unmet.update(evaluation["unmet"])

            if not evaluation["eligible"]:
                continue

            evaluated.append({
                "plan_id": plan["plan_id"],
                "plan_name": plan["name"],
                "price": float(plan["price"]),
                "_monthly_cost": evaluation["monthly_cost"],
                "suitability_score": evaluation["score"],
                "reasons": evaluation["reasons"],
                "limitations": evaluation["limitations"],
                "_unmet": evaluation["unmet"],
            })

        evaluated.sort(
            key=lambda item: (
                -item["suitability_score"],
                item["_monthly_cost"],
                item["plan_id"],
            )
        )

        recommendations = [
            {
                key: value
                for key, value in item.items()
                if key not in {"_monthly_cost", "_unmet"}
            }
            for item in evaluated[:3]
        ]

        if recommendations:
            best = recommendations[0]
            best_plan_id = best["plan_id"]
            result = (
                f"Compared {len(plans)} plans. Best match: "
                f"{best['plan_name']} with a suitability score of "
                f"{best['suitability_score']}/100."
            )
            unmet_requirements = sorted(evaluated[0].get("_unmet", []))
            requires_human_review = False
        else:
            best_plan_id = None
            result = (
                f"Compared {len(plans)} plans. "
                "No plan fits the customer's budget."
            )
            unmet_requirements = sorted(all_unmet)
            requires_human_review = True

        if recommendations and recommendations[0]["limitations"]:
            result += " The best match has some limitations."

        return {
            "result": result,
            "recommendations": recommendations,
            "best_plan_id": best_plan_id,
            "budget_fit": bool(recommendations),
            "unmet_requirements": unmet_requirements,
            "requires_human_review": requires_human_review,
        }
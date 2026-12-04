from .analysis import relevant
from .contracts import Source

SECTORS = {
    "Transport": ("Business", "Check return-leg bookings before scheduling an extra vehicle."),
    "Groceries": ("Business", "Confirm reorder cutoffs for perishable ingredients."),
    "Textiles": ("Business", "Test regional assortments with small replenishment orders."),
    "Hospitality": (
        "Business",
        "Reconcile room reservations with arrival and cancellation policies.",
    ),
    "Agricultural supply": (
        "Agriculture",
        "Check district purchase windows and delivery slots with the buyer.",
    ),
}
SCENARIOS = {
    "Higher demand": (
        "Queues could lengthen at peak times.",
        "Hold a flexible staffing slot rather than committing to permanent capacity.",
    ),
    "Delayed transport": (
        "A late delivery could miss its selling window.",
        "Agree a backup route and notify customers of cutoff times.",
    ),
    "Higher supply costs": (
        "A fixed selling price could leave less margin.",
        "Request updated quotations before confirming orders.",
    ),
    "Weather disruption": (
        "Dispatch or outdoor activity may be interrupted.",
        "Check the district advisory and set a postponement threshold.",
    ),
    "Limited stock": (
        "Fast-moving items could sell out early.",
        "Reserve stock for confirmed orders and agree acceptable substitutes.",
    ),
}


def plan(state: str, sector: str, assumptions: list[str], records: list[Source]):
    dimension, base = SECTORS[sector]
    return {
        "priority": base,
        "scenarios": [SCENARIOS[a] for a in dict.fromkeys(assumptions)],
        "evidence": relevant(records, state, dimension),
    }

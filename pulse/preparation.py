"""Editorial January planning scenarios, not observations or model output."""

from typing import NamedTuple


class Brief(NamedTuple):
    outlook: str
    opportunity: str
    risk: str


BRIEFS = {
    ("Andhra Pradesh", "Culture"): Brief(
        "If village gatherings recur, programme timing will matter more than a statewide attendance estimate.",
        "Coordinate family events with village organisers.",
        "One public celebration does not measure participation elsewhere.",
    ),
    ("Andhra Pradesh", "Business"): Brief(
        "If a retailer replenishes rice before January 31, check the applicable stock limit and price ceiling before placing the order.",
        "Match order sizes to both legal inventory limits and confirmed local orders.",
        "Earlier festive traffic does not establish grocery demand or imply room to raise rice prices.",
    ),
    ("Andhra Pradesh", "Agriculture"): Brief(
        "If local procurement changes following weather damage, dispatch timing may need revision.",
        "Confirm buyer acceptance terms ahead of harvest.",
        "Retail rice prices are not farm-gate paddy prices.",
    ),
    ("Telangana", "Culture"): Brief(
        "If kite events are scheduled, participation will depend on local arrangements.",
        "Confirm event permissions and safe materials with organisers.",
        "Past safety concerns should not be treated as evidence of current attendance.",
    ),
    ("Telangana", "Business"): Brief(
        "If date-specific bookings build, transport and kite retailers may need short replenishment windows.",
        "Check inbound stock and return-trip reservations separately.",
        "Higher fares on selected routes do not establish retail demand.",
    ),
    ("Telangana", "Agriculture"): Brief(
        "If purchase delays persist, growers may have to hold paddy longer or consider another buyer.",
        "Verify appointment and payment dates before sending stock.",
        "Dispatching against an unconfirmed buying slot could add waiting costs.",
    ),
    ("Tamil Nadu", "Culture"): Brief(
        "If planning community meals, distinguish Thai Pongal from cattle observances and visiting days.",
        "Align ingredients and venue availability with the local programme.",
        "Treating all Pongal days as interchangeable can mistime preparations.",
    ),
    ("Tamil Nadu", "Business"): Brief(
        "If a new gift distribution or special bus schedule is announced, check its dates before changing stock or staffing.",
        "Track official distribution contents and return travel notices.",
        "An earlier gift pack is not a standing purchase order.",
    ),
    ("Tamil Nadu", "Agriculture"): Brief(
        "A new procurement notice could change cane delivery opportunities, but past inclusion establishes no entitlement.",
        "Check variety, quality and delivery requirements with the buyer.",
        "Committing cane before an order arrives leaves the grower exposed.",
    ),
    ("Kerala", "Culture"): Brief(
        "If planning a Makaravilakku visit, follow the shrine-specific calendar and booking guidance.",
        "Coordinate visits with confirmed slots.",
        "The pilgrimage calendar does not describe participation across Kerala.",
    ),
    ("Kerala", "Business"): Brief(
        "If the shrine's higher entry limit remains in force, service operators may need to plan for concentrated arrivals.",
        "Align pickup and assistance shifts to confirmed pilgrim bookings.",
        "A higher entry cap is not actual footfall, room occupancy or sales.",
    ),
    ("Kerala", "Agriculture"): Brief(
        "No festival-specific farm outlook follows from the historical paddy-finance evidence.",
        "Check district procurement and settlement notices independently of the pilgrimage.",
        "Using pilgrim arrivals to estimate paddy demand would conflate unrelated signals.",
    ),
    ("Karnataka", "Culture"): Brief(
        "If local households plan Ellu Bella exchanges, verify customs in the community being served.",
        "Ask organisers about locally preferred ingredients.",
        "A documented tradition does not measure purchase volume.",
    ),
    ("Karnataka", "Business"): Brief(
        "If transport costs affect customers, test changes against local bookings rather than assuming a festive surge.",
        "Check operator tariffs before publishing package prices.",
        "Bengaluru fare reporting does not describe rural spending.",
    ),
    ("Karnataka", "Agriculture"): Brief(
        "If cane prices remain disputed locally, delivery and payment decisions may depend on mill terms.",
        "Verify the current written rate with the receiving mill.",
        "A price requested by growers is not a settled procurement price.",
    ),
}

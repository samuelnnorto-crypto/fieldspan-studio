"""Fictional project and service narratives for Fieldspan."""

PROJECTS = [
    dict(
        id="headland",
        name="Headland House",
        sector="Residential",
        place="Cape Kestrel, OR",
        year="2026",
        size="340 m²",
        material="Concrete + steel",
        service="Structural design",
        line="Holding a room above the tide.",
        challenge="A narrow bedrock shelf left almost no room for foundations at the water’s edge. The brief called for an uninterrupted view around the west corner.",
        response="A concrete core set back from the shore anchors the projecting upper floor. Deep edge beams sit within the roof and sill zones, keeping the living room free of visible columns. A recessed glazing line shelters the facade from salt spray.",
        focus="Cantilevered structure, foundation interfaces and facade deflection.",
    ),
    dict(
        id="gorge",
        name="Alder Gorge Crossing",
        sector="Infrastructure",
        place="Alder Creek, WA",
        year="2025",
        size="42 m span",
        material="Weathering steel",
        service="Bridges & access",
        line="A trail that stays above the river.",
        challenge="The steep riverbanks offered little construction access. The design had to keep temporary works clear of the water and preserve a narrow forest approach.",
        response="A through-truss carries the deck between two rock-founded abutments. Repeated steel panels can be assembled on the larger bank, reducing work over the river. Replaceable deck panels give the trail crew access to the connections.",
        focus="Concept options, truss layout and an installation sequence.",
    ),
    dict(
        id="reading-room",
        name="Cedar Reading Hall",
        sector="Civic",
        place="Port Ember, BC",
        year="2025",
        size="1,280 m²",
        material="Mass timber",
        service="Timber engineering",
        line="A canopy for a public reading room.",
        challenge="The library needed a flexible main hall, daylight at the roof and quieter study areas along the edges. The structure would remain visible from every seat.",
        response="A repeated glulam frame opens the center to changing layouts. The roof folds toward clerestory glazing, while a concrete plinth carries the timber above floor level. Concealed steel plates keep the exposed connections compact.",
        focus="Frame geometry, exposed connections and erection tolerances.",
    ),
]
SERVICES = [
    (
        "Structural design",
        "From the first section to the last connection. We compare systems, coordinate the structure with architecture and services, then detail foundations, frames and interfaces for construction.",
    ),
    (
        "Bridges & access",
        "We plan crossings, boardwalks and trail connections around their sites. Options include span studies, constructability reviews and a clear sequence for reaching difficult terrain.",
    ),
    (
        "Timber engineering",
        "We develop timber grids, long-span frames and connections with fabricators. The work covers member layout, moisture protection, transport limits and assembly tolerances.",
    ),
    (
        "Existing structures",
        "We map existing load paths, identify where more information is needed and compare targeted repairs with larger alterations before you commit to a scope.",
    ),
]
BUDGETS = [
    "To be determined",
    "Under $100k",
    "$100k – $500k",
    "$500k – $2m",
    "$2m – $10m",
    "Over $10m",
]
STAGES = ["New", "Reviewing", "Quoted", "Won", "Closed"]

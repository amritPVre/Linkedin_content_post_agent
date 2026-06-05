"""
BAESS.APP LinkedIn Content Topic Library
All topics are tuned for solar PV + BESS engineering audience
across India, GCC, APAC, and US markets.
"""

TOPIC_PILLARS = {
    "solar_engineering": {
        "label": "Solar Engineering Deep-Dive",
        "color": "#F59E0B",
        "topics": [
            {
                "id": "se_001",
                "title": "Inter-row shading losses: the hidden yield killer",
                "pillar": "solar_engineering",
                "post_type": "carousel",
                "angle": "Most engineers use GCR rules of thumb. BAESS.APP calculates actual bypass diode activation cascade across your string configuration.",
                "hashtags": ["#SolarEngineering", "#PVDesign", "#ShadingLoss", "#GCR", "#SolarPV", "#BAESSAPP"],
                "keywords": ["inter-row shading", "GCR optimization", "bypass diode", "string losses", "solar yield"],
            },
            {
                "id": "se_002",
                "title": "Why your PVsyst P90 estimate might be optimistic",
                "pillar": "solar_engineering",
                "post_type": "static",
                "angle": "Interannual variability, soiling assumptions, and degradation stacking can silently inflate your P90 by 3-8%.",
                "hashtags": ["#PVsyst", "#P90", "#SolarYield", "#EnergyModeling", "#SolarPV", "#BAESSAPP"],
                "keywords": ["PVsyst", "P90 yield", "interannual variability", "soiling loss", "degradation"],
            },
            {
                "id": "se_003",
                "title": "String sizing for bifacial modules: 5 mistakes to avoid",
                "pillar": "solar_engineering",
                "post_type": "carousel",
                "angle": "Bifacial gain adds to rear-side Voc in cold conditions. Most string sizing tools miss this and expose inverters to overvoltage.",
                "hashtags": ["#BifacialSolar", "#StringSizing", "#InverterProtection", "#SolarDesign", "#BAESSAPP"],
                "keywords": ["bifacial modules", "string sizing", "Voc temperature", "inverter voltage", "bifacial gain"],
            },
            {
                "id": "se_004",
                "title": "DC:AC ratio above 1.3 — when does it stop making sense?",
                "pillar": "solar_engineering",
                "post_type": "infographic",
                "angle": "Clipping losses vs. LCOE improvement: the crossover point depends on your irradiance profile and inverter cost.",
                "hashtags": ["#DCACreatio", "#SolarDesign", "#InverterSizing", "#LCOE", "#SolarEngineering"],
                "keywords": ["DC AC ratio", "clipping loss", "inverter sizing", "LCOE", "solar economics"],
            },
            {
                "id": "se_005",
                "title": "Soiling loss in India vs GCC: very different problems",
                "pillar": "solar_engineering",
                "post_type": "infographic",
                "angle": "Dust particle size, humidity, and cleaning frequency interact differently in Rajasthan vs Riyadh.",
                "hashtags": ["#SolarIndia", "#SolarGCC", "#SoilingLoss", "#OMSolar", "#SolarPV"],
                "keywords": ["soiling loss", "dust losses", "O&M solar", "India solar", "GCC solar"],
            },
            {
                "id": "se_006",
                "title": "How temperature coefficient actually affects your yield",
                "pillar": "solar_engineering",
                "post_type": "carousel",
                "angle": "At 45°C cell temperature, a -0.35%/°C module loses 3.5% more than datasheet STC. This compounds with soiling and mismatch.",
                "hashtags": ["#SolarModules", "#TemperatureCoefficient", "#YieldAnalysis", "#SolarPV", "#BAESSAPP"],
                "keywords": ["temperature coefficient", "cell temperature", "STC conditions", "module yield", "thermal loss"],
            },
            {
                "id": "se_007",
                "title": "IEC 62446 compliance checklist for commissioning engineers",
                "pillar": "solar_engineering",
                "post_type": "carousel",
                "angle": "Most EPC teams miss 4-5 items on first inspection. Here is the complete checklist.",
                "hashtags": ["#IEC62446", "#SolarCommissioning", "#QualityAssurance", "#SolarEPC", "#BAESSAPP"],
                "keywords": ["IEC 62446", "solar commissioning", "quality assurance", "EPC", "solar testing"],
            },
        ],
    },
    "bess_engineering": {
        "label": "BESS Engineering",
        "color": "#6366F1",
        "topics": [
            {
                "id": "bess_001",
                "title": "C-rate selection for commercial BESS: a decision framework",
                "pillar": "bess_engineering",
                "post_type": "carousel",
                "angle": "1C, 0.5C, 2C — the right choice depends on your revenue stack (peak shaving vs arbitrage vs frequency response).",
                "hashtags": ["#BESS", "#BatteryStorage", "#Crate", "#EnergyStorage", "#BAESSAPP"],
                "keywords": ["C-rate", "BESS sizing", "peak shaving", "frequency response", "energy storage"],
            },
            {
                "id": "bess_002",
                "title": "LFP vs NMC for utility-scale storage in 2025",
                "pillar": "bess_engineering",
                "post_type": "infographic",
                "angle": "Cycle life, thermal runaway risk, energy density, and cost per kWh — side by side for project developers.",
                "hashtags": ["#LFP", "#NMC", "#BatteryChemistry", "#BESS", "#EnergyStorage"],
                "keywords": ["LFP battery", "NMC battery", "battery chemistry", "utility storage", "thermal runaway"],
            },
            {
                "id": "bess_003",
                "title": "State of Health monitoring: what your BMS is missing",
                "pillar": "bess_engineering",
                "post_type": "static",
                "angle": "Capacity fade and impedance rise are two different degradation paths. Monitoring only one gives you false confidence in battery health.",
                "hashtags": ["#BMS", "#StateOfHealth", "#BatteryDegradation", "#BESS", "#BAESSAPP"],
                "keywords": ["state of health", "BMS", "capacity fade", "battery monitoring", "degradation"],
            },
            {
                "id": "bess_004",
                "title": "BESS sizing for a C&I solar + storage project: step by step",
                "pillar": "bess_engineering",
                "post_type": "carousel",
                "angle": "Load profile analysis → peak demand reduction target → energy throughput → battery capacity. The methodology that BAESS.APP automates.",
                "hashtags": ["#BESSSizing", "#CISolar", "#SolarPlusBattery", "#EnergyStorage", "#BAESSAPP"],
                "keywords": ["BESS sizing", "C&I solar", "solar plus storage", "load profile", "peak demand"],
            },
            {
                "id": "bess_005",
                "title": "Why BESS projects fail: the top 5 engineering mistakes",
                "pillar": "bess_engineering",
                "post_type": "carousel",
                "angle": "Undersized BOS, wrong inverter topology, poor thermal management, SOC limits, and grid code non-compliance.",
                "hashtags": ["#BESSDesign", "#EnergyStorage", "#ProjectFailure", "#SolarPlusBattery", "#BAESSAPP"],
                "keywords": ["BESS failure", "battery storage mistakes", "BOS sizing", "thermal management", "grid code"],
            },
        ],
    },
    "market_intelligence": {
        "label": "Market Intelligence",
        "color": "#10B981",
        "topics": [
            {
                "id": "mkt_001",
                "title": "India solar capacity additions: what the 2025 numbers tell us",
                "pillar": "market_intelligence",
                "post_type": "infographic",
                "angle": "State-wise breakdown, tariff trends, and what this means for rooftop vs utility-scale developers.",
                "hashtags": ["#IndiaSolar", "#SolarMarket", "#RenewableEnergy", "#SolarIndia", "#MNRE"],
                "keywords": ["India solar market", "solar capacity", "solar tariff", "MNRE", "renewable energy India"],
            },
            {
                "id": "mkt_002",
                "title": "GCC solar market: where the opportunities are in 2025",
                "pillar": "market_intelligence",
                "post_type": "static",
                "angle": "Saudi Vision 2030, UAE Net Zero 2050, and the role of independent power producers in the region.",
                "hashtags": ["#GCCSolar", "#SaudiVision2030", "#UAESolar", "#MiddleEastSolar", "#RenewableEnergy"],
                "keywords": ["GCC solar", "Saudi Arabia solar", "UAE solar", "Middle East renewables", "IPP"],
            },
            {
                "id": "mkt_003",
                "title": "Solar module prices in 2025: the floor is lower than you think",
                "pillar": "market_intelligence",
                "post_type": "infographic",
                "angle": "Chinese overcapacity has pushed TOPCon module prices to record lows. What this means for project IRR.",
                "hashtags": ["#SolarModulePrices", "#TOPCon", "#SolarMarket", "#ProjectFinance", "#SolarPV"],
                "keywords": ["solar module price", "TOPCon", "Chinese solar", "project IRR", "solar economics"],
            },
            {
                "id": "mkt_004",
                "title": "Africa solar market: the emerging frontier for IPPs",
                "pillar": "market_intelligence",
                "post_type": "static",
                "angle": "Sub-Saharan Africa needs 1,000 GW by 2040. The financing models, risks, and technology requirements are different from APAC.",
                "hashtags": ["#AfricaSolar", "#SolarAfrica", "#IPP", "#RenewableEnergy", "#EnergyAccess"],
                "keywords": ["Africa solar", "Sub-Saharan energy", "IPP Africa", "solar financing", "energy access"],
            },
        ],
    },
    "baess_product": {
        "label": "BAESS.APP Product",
        "color": "#EF4444",
        "topics": [
            {
                "id": "prod_001",
                "title": "How BAESS.APP calculates inter-row shading loss",
                "pillar": "baess_product",
                "post_type": "carousel",
                "angle": "Layer 1-4 cascade methodology: direct shading → electrical mismatch → bypass diode activation → inverter clipping.",
                "hashtags": ["#BAESSAPP", "#SolarSoftware", "#PVDesign", "#SolarEngineering", "#SolarTech"],
                "keywords": ["BAESS APP", "solar software", "shading calculation", "PV design tool", "solar analytics"],
            },
            {
                "id": "prod_002",
                "title": "Why solar engineers in India are switching to BAESS.APP",
                "pillar": "baess_product",
                "post_type": "static",
                "angle": "HelioScope-level accuracy, built for Indian and GCC project conditions, at a fraction of the cost.",
                "hashtags": ["#BAESSAPP", "#SolarSoftware", "#IndianSolar", "#SolarEngineering", "#PVDesign"],
                "keywords": ["BAESS APP", "solar software India", "HelioScope alternative", "PV design India"],
            },
            {
                "id": "prod_003",
                "title": "BAESS.APP feature spotlight: AI-powered string sizing",
                "pillar": "baess_product",
                "post_type": "infographic",
                "angle": "Input your module, inverter, and site conditions. BAESS.APP outputs the optimal string configuration with safety margins.",
                "hashtags": ["#BAESSAPP", "#StringSizing", "#SolarAI", "#SolarSoftware", "#SolarEngineering"],
                "keywords": ["BAESS APP", "string sizing tool", "AI solar", "solar design software"],
            },
        ],
    },
    "thought_leadership": {
        "label": "Thought Leadership",
        "color": "#8B5CF6",
        "topics": [
            {
                "id": "tl_001",
                "title": "The solar engineer's toolkit in 2025: what's changed",
                "pillar": "thought_leadership",
                "post_type": "static",
                "angle": "From hand calculations to AI-assisted design. 13 years in solar, here's what actually matters in the modern workflow.",
                "hashtags": ["#SolarEngineering", "#SolarTech", "#FutureOfSolar", "#RenewableEnergy", "#BAESSAPP"],
                "keywords": ["solar engineering tools", "solar software 2025", "AI solar design", "solar workflow"],
            },
            {
                "id": "tl_002",
                "title": "Why most solar yield reports are wrong (and how to fix them)",
                "pillar": "thought_leadership",
                "post_type": "static",
                "angle": "The three assumptions that consistently inflate modeled vs actual generation, and the methodology to close the gap.",
                "hashtags": ["#SolarYield", "#EnergyModeling", "#SolarPerformance", "#SolarEngineering", "#BAESSAPP"],
                "keywords": ["solar yield report", "energy modeling", "P50 P90", "solar performance ratio", "yield gap"],
            },
            {
                "id": "tl_003",
                "title": "From 0 to 1 MW: what I learned building BAESS.APP",
                "pillar": "thought_leadership",
                "post_type": "static",
                "angle": "Building a SaaS for solar engineers as a solo founder. The product decisions, the mistakes, and what's next.",
                "hashtags": ["#SolarStartup", "#SaaSFounder", "#BAESSAPP", "#SolarTech", "#Founder"],
                "keywords": ["solar startup", "SaaS founder", "solar software startup", "BAESS APP", "solar tech"],
            },
        ],
    },
}


def get_all_topics():
    """Return flat list of all topics."""
    topics = []
    for pillar_data in TOPIC_PILLARS.values():
        topics.extend(pillar_data["topics"])
    return topics


def get_topics_by_type(post_type: str):
    """Filter topics by post type: carousel, static, infographic."""
    return [t for t in get_all_topics() if t["post_type"] == post_type]


def get_topics_by_pillar(pillar: str):
    """Filter topics by pillar key."""
    return TOPIC_PILLARS.get(pillar, {}).get("topics", [])


def get_topic_by_id(topic_id: str):
    """Get a specific topic by ID."""
    for topic in get_all_topics():
        if topic["id"] == topic_id:
            return topic
    return None


def get_pillar_labels():
    """Return dict of pillar_key → display label."""
    return {k: v["label"] for k, v in TOPIC_PILLARS.items()}


def get_next_topic(post_history: list, post_type: str = None):
    """
    Return the topic least recently used for the given post_type.
    Falls back to any topic if type-filtered list is exhausted.
    """
    posted_ids = [h.get("topic_id") for h in post_history if h.get("topic_id")]
    candidates = get_topics_by_type(post_type) if post_type else get_all_topics()

    # Filter out recently used
    unused = [t for t in candidates if t["id"] not in posted_ids[-20:]]
    if unused:
        return unused[0]
    # All used recently — reset cycle
    return candidates[0] if candidates else None

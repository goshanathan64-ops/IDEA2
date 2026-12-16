"""Rule-based, offline blueprint completion for IDEA2APK.

Generated values are suggestions, not user-confirmed requirements.
"""
SECTIONS = [
    "APP IDENTITY", "TARGET USERS", "APP CATEGORY",
    "CORE FEATURES", "USER ACCOUNTS AND PERMISSIONS",
    "SCREENS AND NAVIGATION", "DATABASE AND DATA STORAGE",
    "BUSINESS LOGIC AND WORKFLOWS", "DESIGN AND BRANDING",
    "NOTIFICATIONS AND REMINDERS", "REPORTS AND ANALYTICS",
    "INTERNET AND OFFLINE REQUIREMENTS", "SECURITY AND DATA PROTECTION",
    "MONETIZATION AND PAYMENTS", "TARGET PLATFORMS",
    "TESTING AND RELEASE REQUIREMENTS",
]


def _clean(value, fallback="Not provided by user"):
    value = str(value or "").strip()
    return value if value else fallback


def _feature_list(value):
    if isinstance(value, (list, tuple)):
        raw = value
    else:
        raw = str(value or "").replace("\n", ",").split(",")
    return [str(item).strip() for item in raw if str(item).strip()]


def build_blueprint(data):
    """Return structured blueprint sections with explicit suggestion labels."""
    name = _clean(data.get("name"), "Untitled app")
    description = _clean(data.get("description"))
    target = _clean(data.get("target"))
    category = _clean(data.get("app_type") or data.get("category"), "General")
    features = _feature_list(data.get("features"))
    feature_text = ", ".join(features) if features else "No features supplied; add requirements before implementation."
    category_l = category.lower()
    is_shop = (
        "shop" in category_l or "retail" in category_l or
        "inventory" in category_l or
        str(data.get("template_id", "")) == "shop_inventory" or
        any(word in (name + " " + description).lower()
            for word in ("shop", "stock", "inventory", "retail"))
    )

    if is_shop:
        screens = [
            "Dashboard — sales summary, stock alerts and quick actions",
            "Products — add, view, edit and search products",
            "Sales — record transactions and review sales",
            "Customers — save customer contact records",
            "Expenses — record and review business expenses",
            "Reports — daily and monthly summaries",
            "Settings — currency, backup and app preferences",
        ]
        workflows = [
            "Add or update a product and its opening stock.",
            "Record a sale; validate available stock before saving.",
            "Deduct sold quantities only after a successful sale.",
            "Keep USD and ZiG transactions separate; never combine currencies as if they were equivalent.",
            "Calculate revenue, expenses and estimated profit only from correctly classified records.",
            "Warn when stock reaches or falls below its configured threshold.",
        ]
        reports = [
            "Daily and monthly sales totals, separated by currency.",
            "Expenses by date and currency.",
            "Estimated gross profit only when product cost prices are recorded.",
            "Current stock levels and low-stock list.",
        ]
        reminders = ["Low-stock reminders based on each product's threshold."]
        design = "Suggested: clean, simple mobile layout; NexGen blue and white palette; readable labels and large touch targets."
        database = "Suggested: local SQLite database with products, sales, sale_items, customers, expenses and settings tables."
    else:
        screens = [
            "Dashboard — overview and primary actions",
            "Main records — create, view, search and update the app's core records",
            "Reports — summaries relevant to the selected app category",
            "Settings — preferences, backup and app information",
        ]
        workflows = [
            "Create a record, validate required fields, and save it locally.",
            "Allow users to view, search and update saved records.",
            "Confirm before destructive actions.",
            "Show clear success and error messages.",
        ]
        reports = ["Suggested: basic totals and date-based summaries for the app's core records."]
        reminders = ["Suggested: reminders only where the app's workflow requires them."]
        design = "Suggested: simple, accessible mobile layout with clear navigation and readable controls."
        database = "Suggested: local SQLite database; table structure to be refined from the app's confirmed features."

    sections = [
        ("APP IDENTITY", [
            "Name: " + name,
            "Description: " + description,
            "Logo/version: Not supplied; suggested version 1.0 with a placeholder logo.",
        ]),
        ("TARGET USERS", [target]),
        ("APP CATEGORY", [category]),
        ("CORE FEATURES", features or ["Not supplied — user review required."]),
        ("USER ACCOUNTS AND PERMISSIONS", [
            "Suggested for first release: no online registration; single local-device user.",
            "No role-based permissions specified; add roles only if required.",
        ]),
        ("SCREENS AND NAVIGATION", screens),
        ("DATABASE AND DATA STORAGE", [
            database,
            "Suggested: validate inputs and preserve records between app sessions.",
        ]),
        ("BUSINESS LOGIC AND WORKFLOWS", workflows),
        ("DESIGN AND BRANDING", [
            design,
            "Logo and exact visual assets are not supplied.",
        ]),
        ("NOTIFICATIONS AND REMINDERS", reminders),
        ("REPORTS AND ANALYTICS", reports),
        ("INTERNET AND OFFLINE REQUIREMENTS", [
            "Suggested: core functions work offline and store data on the device.",
            "Internet should only be needed for optional online services, if later approved.",
        ]),
        ("SECURITY AND DATA PROTECTION", [
            "Require confirmation before deleting records.",
            "Suggested: validate inputs and handle database errors without losing existing records.",
            "Provide a user-controlled backup/restore path where supported.",
        ]),
        ("MONETIZATION AND PAYMENTS", [
            "Suggested: no monetization or payment processing in the first release.",
            "No payment gateway or online checkout has been requested.",
        ]),
        ("TARGET PLATFORMS", [
            "Android app (APK).",
            "Minimum Android compatibility must be confirmed against the actual build configuration and test device.",
        ]),
        ("TESTING AND RELEASE REQUIREMENTS", [
            "Test all main screens and create/read/update/delete flows.",
            "Test offline operation and data persistence after closing and reopening the app.",
            "Test validation, destructive-action confirmation and backup/restore.",
            "Build APK, install on a test Android device and verify core functionality.",
        ]),
    ]

    return {
        "version": 2,
        "sections": [
            {"title": title, "items": items, "status": "suggested"}
            for title, items in sections
        ],
        "user_inputs": {
            "name": name,
            "description": description,
            "target": target,
            "category": category,
            "features": features,
        },
        "notice": "Suggested sections are generated offline from rules. Review and edit them before approving; they are not verified facts or implemented features.",
    }


def format_blueprint(blueprint):
    lines = [
        "IDEA2APK COMPLETE APP BLUEPRINT — V2",
        "=====================================",
        "",
        "IMPORTANT: Suggestions are proposals. Review and approve before code generation.",
        "",
    ]
    for index, section in enumerate(blueprint.get("sections", []), 1):
        lines.append("{}. {}".format(index, section.get("title", "SECTION")))
        for item in section.get("items", []):
            lines.append("- " + str(item))
        lines.append("")
    lines.append("NEXT STEP: Edit and approve this blueprint before generating application code.")
    return "\n".join(lines)

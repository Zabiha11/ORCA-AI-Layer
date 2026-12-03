PROVIDER_CONFIG = {
    "orca-primary": {
        "failure_rate": 0.15,
        "malformed_rate": 0.05,
        "input_cost": 3.00,
        "output_cost": 15.00,
        "seed": 42
    },
    "orca-fallback": {
        "failure_rate": 0.02,
        "malformed_rate": 0.25,
        "input_cost": 0.50,
        "output_cost": 1.50,
        "seed": 42
    }
}

MAX_ATTEMPTS = 3
FALLBACK_ATTEMPTS = 1
INITIAL_BACKOFF = 0.1
BACKOFF_MULTIPLIER = 2
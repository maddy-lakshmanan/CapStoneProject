class Config:
    """Configuration for local runs. Update `worker_model` to your model name or endpoint."""

    # For local testing this can be a placeholder string. In production set to real model id.
    worker_model = "local-test-model"


config = Config()

"""FlowIQ Predict — capa modular de anticipación (no reemplaza el motor existente)."""

from flowiq_core.predict.anticipator import anticipate_risks, predict_snapshot

__all__ = ["anticipate_risks", "predict_snapshot"]

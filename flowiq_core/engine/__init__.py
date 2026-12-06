"""FlowIQ Engineering Engine — capa tipada sobre simulación/optimización existentes."""

from flowiq_core.engine.registry import CAPABILITY_REGISTRY, get_capability, list_capabilities
from flowiq_core.engine.strategy import StrategyProposal, StrategyOp
from flowiq_core.engine.compiler import compile_strategy, validate_strategy
from flowiq_core.engine.evaluate import evaluate_strategy_set, belief_from_strategy

__all__ = [
    "CAPABILITY_REGISTRY",
    "get_capability",
    "list_capabilities",
    "StrategyProposal",
    "StrategyOp",
    "compile_strategy",
    "validate_strategy",
    "evaluate_strategy_set",
    "belief_from_strategy",
]

"""Máquina de estados de investigación — el servidor autoriza transiciones."""

from __future__ import annotations

from enum import Enum


class InvestigationState(str, Enum):
    IDLE = "IDLE"
    INTENT_IDENTIFIED = "INTENT_IDENTIFIED"
    CONTEXT_LOADING = "CONTEXT_LOADING"
    CONTEXT_READY = "CONTEXT_READY"
    INVESTIGATING = "INVESTIGATING"
    INFORMATION_REQUIRED = "INFORMATION_REQUIRED"
    HYPOTHESIS_PROPOSED = "HYPOTHESIS_PROPOSED"
    ALTERNATIVE_DRAFTED = "ALTERNATIVE_DRAFTED"
    VALIDATION_REQUIRED = "VALIDATION_REQUIRED"
    AWAITING_USER_CONFIRMATION = "AWAITING_USER_CONFIRMATION"
    EVALUATING = "EVALUATING"
    EVALUATED = "EVALUATED"
    RESULT_REJECTED = "RESULT_REJECTED"
    RESULT_ACCEPTABLE = "RESULT_ACCEPTABLE"
    DECISION_REQUIRED = "DECISION_REQUIRED"
    EXPERIENCE_DRAFTED = "EXPERIENCE_DRAFTED"
    EXPERIENCE_APPROVED = "EXPERIENCE_APPROVED"
    EXPERIENCE_PERSISTED = "EXPERIENCE_PERSISTED"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    INCONCLUSIVE = "INCONCLUSIVE"


# Grafo permitido (subset práctico). El LLM propone; el servidor decide.
ALLOWED_TRANSITIONS: dict[InvestigationState, set[InvestigationState]] = {
    InvestigationState.IDLE: {
        InvestigationState.INTENT_IDENTIFIED,
        InvestigationState.CONTEXT_LOADING,
        InvestigationState.FAILED,
    },
    InvestigationState.INTENT_IDENTIFIED: {
        InvestigationState.CONTEXT_LOADING,
        InvestigationState.INVESTIGATING,
        InvestigationState.COMPLETED,
        InvestigationState.FAILED,
    },
    InvestigationState.CONTEXT_LOADING: {
        InvestigationState.CONTEXT_READY,
        InvestigationState.FAILED,
    },
    InvestigationState.CONTEXT_READY: {
        InvestigationState.INVESTIGATING,
        InvestigationState.INFORMATION_REQUIRED,
        InvestigationState.COMPLETED,
    },
    InvestigationState.INVESTIGATING: {
        InvestigationState.INFORMATION_REQUIRED,
        InvestigationState.HYPOTHESIS_PROPOSED,
        InvestigationState.ALTERNATIVE_DRAFTED,
        InvestigationState.EVALUATED,
        InvestigationState.INCONCLUSIVE,
        InvestigationState.COMPLETED,
        InvestigationState.FAILED,
    },
    InvestigationState.INFORMATION_REQUIRED: {
        InvestigationState.INVESTIGATING,
        InvestigationState.ALTERNATIVE_DRAFTED,
        InvestigationState.INCONCLUSIVE,
        InvestigationState.COMPLETED,
    },
    InvestigationState.HYPOTHESIS_PROPOSED: {
        InvestigationState.ALTERNATIVE_DRAFTED,
        InvestigationState.INFORMATION_REQUIRED,
        InvestigationState.INVESTIGATING,
    },
    InvestigationState.ALTERNATIVE_DRAFTED: {
        InvestigationState.VALIDATION_REQUIRED,
        InvestigationState.AWAITING_USER_CONFIRMATION,
        InvestigationState.FAILED,
    },
    InvestigationState.VALIDATION_REQUIRED: {
        InvestigationState.AWAITING_USER_CONFIRMATION,
        InvestigationState.FAILED,
        InvestigationState.ALTERNATIVE_DRAFTED,
    },
    InvestigationState.AWAITING_USER_CONFIRMATION: {
        InvestigationState.EVALUATING,
        InvestigationState.ALTERNATIVE_DRAFTED,
        InvestigationState.COMPLETED,
        InvestigationState.FAILED,
    },
    InvestigationState.EVALUATING: {
        InvestigationState.EVALUATED,
        InvestigationState.FAILED,
        InvestigationState.INCONCLUSIVE,
    },
    InvestigationState.EVALUATED: {
        InvestigationState.RESULT_ACCEPTABLE,
        InvestigationState.RESULT_REJECTED,
        InvestigationState.DECISION_REQUIRED,
        InvestigationState.INCONCLUSIVE,
    },
    InvestigationState.RESULT_REJECTED: {
        InvestigationState.DECISION_REQUIRED,
        InvestigationState.COMPLETED,
        InvestigationState.ALTERNATIVE_DRAFTED,
    },
    InvestigationState.RESULT_ACCEPTABLE: {
        InvestigationState.DECISION_REQUIRED,
        InvestigationState.EXPERIENCE_DRAFTED,
        InvestigationState.COMPLETED,
    },
    InvestigationState.DECISION_REQUIRED: {
        InvestigationState.EXPERIENCE_DRAFTED,
        InvestigationState.COMPLETED,
        InvestigationState.RESULT_REJECTED,
    },
    InvestigationState.EXPERIENCE_DRAFTED: {
        InvestigationState.EXPERIENCE_APPROVED,
        InvestigationState.COMPLETED,
        InvestigationState.FAILED,
    },
    InvestigationState.EXPERIENCE_APPROVED: {
        InvestigationState.EXPERIENCE_PERSISTED,
        InvestigationState.FAILED,
    },
    InvestigationState.EXPERIENCE_PERSISTED: {InvestigationState.COMPLETED},
    InvestigationState.COMPLETED: {InvestigationState.IDLE, InvestigationState.INTENT_IDENTIFIED},
    InvestigationState.FAILED: {InvestigationState.IDLE, InvestigationState.INTENT_IDENTIFIED},
    InvestigationState.INCONCLUSIVE: {InvestigationState.IDLE, InvestigationState.INTENT_IDENTIFIED, InvestigationState.INVESTIGATING},
}


def can_transition(current: InvestigationState, nxt: InvestigationState) -> bool:
    return nxt in ALLOWED_TRANSITIONS.get(current, set())

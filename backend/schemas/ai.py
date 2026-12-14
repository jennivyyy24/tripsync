from pydantic import BaseModel, Field
from typing import Literal
from datetime import time


class PreferenceConflict(BaseModel):
    topic: str = Field(
        description="The topic of disagreement"
    )

    affected_member_ids: list[int] = Field(
        description="IDs of members involved in the conflict"
    )

    explanation: str = Field(
        description="Explanation of the conflicting preferences"
    )

    suggested_compromise: str = Field(
        description="A fair way to accommodate the members"
    )


class GroupAnalysis(BaseModel):
    summary: str = Field(
        description="Overall summary of the group's travel preferences"
    )

    shared_interests: list[str] = Field(
        description="Interests shared by multiple group members"
    )

    conflicts: list[PreferenceConflict] = Field(
        description="Identified conflicts between group members"
    )

    planning_priorities: list[str] = Field(
        description="Important considerations for itinerary generation"
    )
    
class ItineraryActivity(BaseModel):
    proposal_id: int = Field(
        gt=0,
        description="ID of an existing group place proposal"
    )

    start_time: time = Field(
        description="Suggested activity start time"
    )

    end_time: time = Field(
        description="Suggested activity end time"
    )

    notes: str = Field(
        description="Brief explanation or planning notes"
    )

class DailyItinerary(BaseModel):
    day_number: int = Field(
        gt=0,
        description="Day number starting from 1"
    )

    theme: str = Field(
        description="Short theme describing the day's plan"
    )

    activities: list[ItineraryActivity] = Field(
        description="Activities in chronological order"
    )

class ItineraryAlternative(BaseModel):
    title: str = Field(
        description="Short descriptive itinerary title"
    )

    strategy: Literal[
        "balanced",
        "budget_focused",
        "must_visit_focused"
    ] = Field(
        description="Primary planning strategy"
    )

    explanation: str = Field(
        description="Explanation of the itinerary's approach"
    )

    days: list[DailyItinerary] = Field(
        min_length=1,
        description="Daily travel schedules"
    )

class ItineraryGeneration(BaseModel):
    alternatives: list[ItineraryAlternative] = Field(
        min_length=3,
        max_length=3,
        description="Three distinct itinerary alternatives"
    )
    
class ValidationIssue(BaseModel):
    code: str
    message: str

    day_number: int | None = None
    proposal_id: int | None = None

    affected_member_ids: list[int] = Field(
        default_factory=list
    )
    
class BudgetValidationResult(BaseModel):
    currency: str

    total_known_cost_per_person: float

    group_budget_limit_per_person: float | None

    unknown_cost_proposal_ids: list[int] = Field(
        default_factory=list
    )

    remaining_budget_by_member: dict[int, float] = Field(
        default_factory=dict
    )

    over_budget_member_ids: list[int] = Field(
        default_factory=list
    )

    missing_budget_member_ids: list[int] = Field(
        default_factory=list
    )

    is_budget_compliant: bool
    
class ItineraryValidationResult(BaseModel):
    title: str
    strategy: str

    is_valid: bool

    errors: list[ValidationIssue] = Field(
        default_factory=list
    )

    warnings: list[ValidationIssue] = Field(
        default_factory=list
    )

    budget: BudgetValidationResult

    activity_count: int = Field(ge=0)

    unique_proposal_count: int = Field(ge=0)
    
class BatchValidationResult(BaseModel):
    is_valid: bool

    alternative_count: int = Field(ge=0)

    valid_alternative_count: int = Field(ge=0)

    invalid_alternative_count: int = Field(ge=0)

    errors: list[ValidationIssue] = Field(
        default_factory=list
    )

    warnings: list[ValidationIssue] = Field(
        default_factory=list
    )

    alternatives: list[ItineraryValidationResult]
    
class MemberSatisfactionResult(BaseModel):
    user_id: int
    name: str

    # Total submitted votes
    total_must_visit: int = Field(ge=0)
    total_likes: int = Field(ge=0)
    total_dislikes: int = Field(ge=0)

    # Included preferences
    included_must_visit: int = Field(ge=0)
    included_likes: int = Field(ge=0)
    included_dislikes: int = Field(ge=0)

    # Weighted preference scores
    maximum_positive_weight: int = Field(ge=0)
    achieved_weight: int

    # Normalized scores
    satisfaction_score: float | None = Field(
        default=None, ge=0, le=100
    )

    must_visit_fulfillment_rate: float | None = Field(
        default=None, ge=0, le=100
    )

    # Proposal-level details
    included_must_visit_ids: list[int] = Field(
        default_factory=list
    )

    excluded_must_visit_ids: list[int] = Field(
        default_factory=list
    )

    included_like_ids: list[int] = Field(
        default_factory=list
    )

    included_dislike_ids: list[int] = Field(
        default_factory=list
    )
    
class GroupFairnessResult(BaseModel):
    # Scoring coverage
    member_count: int = Field(ge=0)
    scored_member_count: int = Field(ge=0)
    unscored_member_ids: list[int] = Field(
        default_factory=list
    )

    scoring_coverage_rate: float = Field(
        ge=0, le=100
    )

    # Group satisfaction
    average_satisfaction: float | None = Field(
        default=None, ge=0, le=100
    )

    minimum_satisfaction: float | None = Field(
        default=None, ge=0, le=100
    )

    maximum_satisfaction: float | None = Field(
        default=None, ge=0, le=100
    )

    # Fairness metrics
    satisfaction_std: float | None = Field(
        default=None, ge=0, le=50
    )

    satisfaction_gap: float | None = Field(
        default=None, ge=0, le=100
    )

    fairness_score: float | None = Field(
        default=None, ge=0, le=100
    )

    # Group must-visit fulfillment
    total_must_visit_votes: int = Field(ge=0)
    fulfilled_must_visit_votes: int = Field(ge=0)

    must_visit_fulfillment_rate: float | None = Field(
        default=None, ge=0, le=100
    )

    # Identify least-satisfied members
    lowest_satisfaction_member_ids: list[int] = Field(
        default_factory=list
    )
    
class ItineraryEvaluationResult(BaseModel):
    title: str
    strategy: str

    # Individual evaluations
    member_satisfaction: list[MemberSatisfactionResult]

    # Group evaluation
    group_fairness: GroupFairnessResult

    # Validation results from 13.5
    validation: ItineraryValidationResult
    
class CompromiseProposal(BaseModel):

    proposal_id: int
    place_name: str
    estimated_cost: float | None = None
    is_verified: bool
    
class MemberCompromiseResult(BaseModel):

    user_id: int
    name: str

    satisfaction_score: float | None

    must_visit_fulfillment_rate: float | None

    included_must_visits: list[CompromiseProposal]
    excluded_must_visits: list[CompromiseProposal]

    included_likes: list[CompromiseProposal]
    excluded_likes: list[CompromiseProposal]

    included_dislikes: list[CompromiseProposal]

    budget: float | None
    remaining_budget: float | None

    summary: str
    
class ProposalConflictResult(BaseModel):

    proposal: CompromiseProposal

    is_included: bool

    must_visit_member_ids: list[int]
    like_member_ids: list[int]
    dislike_member_ids: list[int]

    fulfilled_member_ids: list[int]
    compromised_member_ids: list[int]

    summary: str
    
class BudgetTradeoffResult(BaseModel):

    proposal: CompromiseProposal

    affected_member_ids: list[int]

    currency: str

    current_cost_per_person: float

    group_budget_limit_per_person: float | None

    additional_cost_per_person: float | None

    projected_cost_per_person: float | None

    projected_remaining_budget: float | None

    can_fit_budget: bool | None

    summary: str

class FairnessExplanationResult(BaseModel):

    average_satisfaction: float | None

    minimum_satisfaction: float | None

    maximum_satisfaction: float | None

    satisfaction_gap: float | None

    fairness_score: float | None

    scoring_coverage_rate: float

    imbalance_level: Literal[
        "low",
        "moderate",
        "high",
        "very_high",
        "unknown"
    ]

    lowest_satisfaction_member_ids: list[int]

    lowest_satisfaction_member_names: list[str]

    summary: str
    
class ItineraryCompromiseResult(BaseModel):

    title: str

    strategy: Literal[
        "balanced",
        "budget_focused",
        "must_visit_focused"
    ]

    member_compromises: list[MemberCompromiseResult]

    proposal_conflicts: list[ProposalConflictResult]

    budget_tradeoffs: list[BudgetTradeoffResult]

    fairness: FairnessExplanationResult

    summary: str

    limitations: list[str] = Field(
        default_factory=list
    )
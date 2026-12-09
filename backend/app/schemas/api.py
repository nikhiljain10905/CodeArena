from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ChallengeCFRequest(BaseModel):
    cf_handle: str = Field(..., min_length=2, max_length=64)


class ChallengeCFResponse(BaseModel):
    cf_handle: str
    token: str
    contest_id: int
    problem_index: str
    problem_url: str
    expires_in_seconds: int
    instruction: str


class VerifyCFRequest(BaseModel):
    cf_handle: str = Field(..., min_length=2, max_length=64)
    token: str = Field(..., min_length=4, max_length=64)
    demo_bypass: bool = Field(
        default=False,
        description="Optional local test/demo flag when CF submissions cannot be triggered live.",
    )


class SignupRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=64)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    cf_handle: str = Field(..., min_length=2, max_length=64)


class LoginRequest(BaseModel):
    identifier: str = Field(..., min_length=2, max_length=255, description="Username, email, or Codeforces handle")
    password: str = Field(..., min_length=1, max_length=128)


class UserProfileResponse(BaseModel):
    id: UUID
    username: Optional[str] = None
    email: Optional[str] = None
    cf_handle: str
    cf_rating: int
    platform_elo: int
    tag_vector: Dict[str, Any]
    verified_at: Optional[datetime] = None


class AuthSessionResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserProfileResponse


class VerifyCFResponse(BaseModel):
    verified: bool
    user: UserProfileResponse
    message: str


class CreateRoomRequest(BaseModel):
    cf_handle: Optional[str] = Field(default=None, min_length=2, max_length=64)
    mode: Literal["ICPC", "LOCKOUT", "SOLO"] = "ICPC"
    format: Literal["1v1", "2v2", "solo"] = "1v1"
    duration_minutes: int = Field(default=90, ge=10, le=180)


class JoinRoomRequest(BaseModel):
    room_code: str = Field(..., min_length=4, max_length=12)
    cf_handle: Optional[str] = Field(default=None, min_length=2, max_length=64)
    team_index: Optional[Literal[0, 1]] = None


class ReadyToggleRequest(BaseModel):
    cf_handle: str
    is_ready: Optional[bool] = None


class ParticipantOut(BaseModel):
    user_id: UUID
    cf_handle: str
    cf_rating: int
    platform_elo: int
    team_index: int
    is_ready: bool
    score: int
    penalty_minutes: int
    elo_delta: int


class MatchProblemOut(BaseModel):
    id: UUID
    team_index: int
    slot: str
    contest_id: int
    problem_index: str
    problem_name: str
    problem_rating: int
    tags: List[str]
    points: int
    predicted_prob: float
    ml_reason: str
    solved_by_team: Optional[int] = None
    solved_by_handle: Optional[str] = None
    solved_at: Optional[datetime] = None
    locked_by_team: Optional[int] = None
    wrong_attempts: int = 0
    problem_url: str


class RoomStateResponse(BaseModel):
    match_id: UUID
    room_code: str
    mode: Literal["ICPC", "LOCKOUT", "SOLO"]
    format: Literal["1v1", "2v2", "solo"]
    status: str
    duration_minutes: int
    created_by_user_id: Optional[UUID] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    winner_team: Optional[int] = None
    participants: List[ParticipantOut]
    problems: List[MatchProblemOut]


class MLGenerateRequest(BaseModel):
    team_0_handles: List[str] = Field(..., min_length=1, max_length=2)
    team_1_handles: List[str] = Field(..., min_length=1, max_length=2)
    mode: Literal["ICPC", "LOCKOUT"] = "ICPC"
    exclude_problems: List[str] = Field(default_factory=list)


class GeneratedProblemSlot(BaseModel):
    slot: str
    points: int
    target_prob: float
    predicted_prob: float
    contest_id: int
    problem_index: str
    problem_name: str
    problem_rating: int
    tags: List[str]
    ml_reason: str
    problem_url: str


class MLGenerateResponse(BaseModel):
    team_0_vector: Dict[str, Any]
    team_1_vector: Dict[str, Any]
    team_0_problems: List[GeneratedProblemSlot]
    team_1_problems: List[GeneratedProblemSlot]
    generation_ms: float


class SoloPracticeRequest(BaseModel):
    cf_handle: Optional[str] = Field(default=None, min_length=2, max_length=64)
    focus_topics: List[str] = Field(default_factory=list)
    duration_minutes: int = Field(default=90, ge=15, le=180)
    create_room: bool = True


class SoloPracticeResponse(BaseModel):
    cf_handle: str
    detected_weaknesses: List[str]
    applied_topics: List[str]
    tag_vector: Dict[str, Any]
    problems: List[GeneratedProblemSlot]
    generation_ms: float
    room: Optional[RoomStateResponse] = None


class SubmissionEventOut(BaseModel):
    cf_submission_id: int
    cf_handle: str
    team_index: int
    slot: str
    verdict: str
    submitted_at: datetime
    elapsed_minutes: float


class MatchAnalyticsResponse(BaseModel):
    match: RoomStateResponse
    submissions: List[SubmissionEventOut]
    tag_radar: List[Dict[str, Any]]
    solve_timeline: List[Dict[str, Any]]
    team_summaries: List[Dict[str, Any]]

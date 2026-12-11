from hashlib import sha256
from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator

class Record(BaseModel):
    model_config = ConfigDict(extra='forbid')

class Profile(Record):
    academic_stage: int = Field(2, ge=1, le=6)
    major: str = 'synthetic computing'
    interests: list[str] = Field(default_factory=list)
    career_goals: list[str] = Field(default_factory=list)
    grade_priority: float = Field(.5, ge=0, le=1)
    career_relevance_priority: float = Field(.5, ge=0, le=1)
    interest_priority: float = Field(.5, ge=0, le=1)
    risk_tolerance: float = Field(.5, ge=0, le=1)
    workload_sensitivity: float = Field(.5, ge=0, le=1)
    grade_risk_sensitivity: float = Field(.5, ge=0, le=1)
    self_efficacy: float = Field(.5, ge=0, le=1)
    openness_to_evidence: float = Field(.5, ge=0, le=1)
    peer_influence_sensitivity: float = Field(.5, ge=0, le=1)
    decision_style: str = 'balanced'
    completed_courses: list[str] = Field(default_factory=list)
    unavailable_slots: list[str] = Field(default_factory=list)
    max_credits: int = Field(30, ge=0)
    sources: dict[str, Literal['observed','configured','inferred']] = Field(default_factory=dict)

    @model_validator(mode='after')
    def provenance(self):
        if set(self.sources) - (set(type(self).model_fields) - {'sources'}):
            raise ValueError('unknown profile source field')
        self.sources = {k: self.sources.get(k, 'configured') for k in type(self).model_fields if k != 'sources'}
        return self

class Agent(Record):
    id: str
    label: str
    provenance: Literal['synthetic','configured','observed'] = 'configured'
    participant_id: str | None = None
    profile: Profile = Field(default_factory=Profile)
    profile_description: str = Field('', max_length=6000)
    sharing_propensity: float | None = Field(None, ge=0, le=1)


def snapshot_agent(agent):
    if agent.get('sharing_propensity') is None:
        # A reproducible modeling assumption, independent of receptiveness to peers.
        bucket = int.from_bytes(sha256(agent['id'].encode()).digest()[:4], 'big') % 11
        agent = {**agent, 'sharing_propensity': (35 + 5 * bucket) / 100,
                 'sharing_propensity_source': 'synthetic_assumption'}
    return describe_agent(agent)


def describe_agent(agent):
    if agent.get('profile_description', '').strip():
        return agent
    profile = agent['profile']
    priorities = sorted([
        ('兴趣', profile['interest_priority']),
        ('职业相关性', profile['career_relevance_priority']),
        ('成绩', profile['grade_priority']),
        ('工作量', profile['workload_sensitivity']),
    ], key=lambda item: -item[1])
    weights = '、'.join(f'{label} {value:.0%}' for label, value in priorities)
    interests = ('、'.join(profile['interests']) or '未设定')[:80]
    goals = ('、'.join(profile['career_goals']) or '未设定')[:80]
    major = profile['major'][:60]
    description = (
        f'第 {profile["academic_stage"]} 学年，专业方向为{major}。'
        f'关注领域：{interests}。职业目标：{goals}。'
        f'选课关注度为{weights}，风险容忍度为 {profile["risk_tolerance"]:.0%}。'
        f'对新证据的开放度为 {profile["openness_to_evidence"]:.0%}，'
        f'对同伴信息的敏感度为 {profile["peer_influence_sensitivity"]:.0%}。'
    )
    return {**agent, 'profile_description': description}

class Course(Record):
    id: str
    code: str
    name: str
    description: str = ''
    stages: list[int] = [2,3]
    credits: int = Field(5, gt=0)
    prerequisites: list[str] = []
    slots: list[str] = []
    topics: list[str] = []
    careers: list[str] = []
    assessment_structure: dict[str,float] = {}
    workload: float | None = Field(None, ge=0, le=1)
    historical_grades: list[dict] = []
    scenario_attributes: dict = {}
    past_papers: bool | None = None
    source: str
    updated_at: str | None = None
    reliability: float = Field(.5, ge=0, le=1)
    provenance: Literal['synthetic','observed','configured'] = 'configured'

    @model_validator(mode='after')
    def validate_data(self):
        if self.assessment_structure and (any(v < 0 or v > 1 for v in self.assessment_structure.values()) or abs(sum(self.assessment_structure.values())-1) > .001):
            raise ValueError('assessment proportions must sum to 1')
        if any(not g.get('year') or not g.get('source') for g in self.historical_grades):
            raise ValueError('historical grades require year and source')
        return self

class Relation(Record):
    id: str
    source_agent_id: str
    target_agent_id: str
    relationship_type: Literal['friend','classmate','acquaintance','study_partner'] = 'friend'
    trust_score: float = Field(.6, ge=0, le=1)
    perceived_expertise: dict[str,float] = {}
    interaction_frequency: float = Field(.7, ge=0, le=1)
    relationship_strength: float = Field(.6, ge=0, le=1)
    source: str = 'configured'
    updated_at: str | None = None

    @model_validator(mode='after')
    def expertise_bounds(self):
        if any(not 0<=v<=1 for v in self.perceived_expertise.values()):
            raise ValueError('expertise must be between 0 and 1')
        return self

Source = Literal['official_fact','personal_experience','hearsay','opinion','inference','rumor']
BeliefField = Literal['interest_fit','career_value_belief','expected_workload','perceived_difficulty','expected_grade_attractiveness','confidence_in_success','information_confidence','social_support']

class Claim(Record):
    course_id: str
    field: BeliefField
    value: float = Field(ge=0, le=1)
    evidence_ids: list[str] = []

class InformationEvent(Record):
    round: int = Field(ge=1)
    course_id: str
    source_type: Source
    text: str
    recipients: list[str] = []
    claims: list[Claim] = []
    provenance: Literal['synthetic','configured','observed'] = 'configured'

class Experiment(Record):
    name: str
    research_question: str = 'RQ1-RQ3'
    scenario_id: str = 'synthetic-scenario'
    information_versions: dict[Literal['initial','after'], str] = {}
    agent_ids: list[str] = Field(min_length=1)
    course_ids: list[str] = Field(min_length=1)
    rounds: int = Field(3, ge=1, le=100)
    message_limit: int = Field(12, ge=0, le=500)
    repeats: int = Field(2, ge=1, le=100)
    seed: int = 42
    interaction: Literal['none','random','network'] = 'network'
    frequency: float = Field(1, ge=0, le=1)
    trust_override: float | None = Field(None, ge=0, le=1)
    source_override: Source | None = None
    persistent_memory: bool = True
    reflection: bool = True
    reflection_interval: int = Field(1, ge=1)
    dynamic_trust: bool = True
    planning: bool = False
    decision_model: Literal['utility','baseline','calibrated','learned','qwen'] = 'utility'
    weights: dict[str,float] = {}
    temperature: float = Field(.2, gt=0, le=10)
    sample_choice: bool = False
    external_events: list[InformationEvent] = []
    initial_belief_overrides: dict[str, dict[BeliefField, float]] = {}

    @model_validator(mode='after')
    def checks(self):
        if any(c not in self.course_ids or any(not 0<=v<=1 for v in fields.values()) for c,fields in self.initial_belief_overrides.items()):
            raise ValueError('Invalid initial belief override')
        if len(set(self.agent_ids)) != len(self.agent_ids) or len(set(self.course_ids)) != len(self.course_ids):
            raise ValueError('duplicate IDs')
        if any(e.round > self.rounds or e.course_id not in self.course_ids or set(e.recipients)-set(self.agent_ids) for e in self.external_events):
            raise ValueError('event outside experiment scope')
        if any(k not in {'interest','career','grade','workload','risk','social'} or not 0 <= v <= 10 for k,v in self.weights.items()):
            raise ValueError('invalid decision weights')
        return self

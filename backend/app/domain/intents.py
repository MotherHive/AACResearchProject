from dataclasses import dataclass

@dataclass
class IntentDefinition:
    description: str
    specifics: dict[str, str]


INTENT_DEFINITIONS = {
    "question": IntentDefinition(
        description="Ask a question to learn information. Not rhetorical or a command.",
        specifics={
            "ask_detail": "Ask for a specific detail.",
            "ask_reason": "Ask why something happened.",
            "ask_confirmation": "Ask whether something is correct.",
        },
    ),
    "request": IntentDefinition(
        description="Ask for something you want, help, or permission.",
        specifics={
            "item": "Ask to have something for yourself.",
            "help": "Ask for help with something.",
            "permission": "Ask to do or join something.",
        },
    ),
    "offer": IntentDefinition(
        description="Offer to provide, share, or do something for the partner.",
        specifics={
            "share": "Offer to share something.",
            "help": "Offer to help with something.",
            "join": "Offer to join the partner in an activity.",
        },
    ),

    "feedback": IntentDefinition(
        description="Express agreement, disagreement, or uncertainty.",
        specifics={
            "agree": "Agree with what was said.",
            "disagree": "Disagree with what was said.",
            "unsure": "Express uncertainty about what was said.",
        },
    ),

    "fix": IntentDefinition(
        description="Repair or clarify a conversational element.",
        specifics={
            "clarify": "Ask what something means.",
            "correct": "Correct a misunderstanding.",
            "repeat": "Ask the partner to say something again.",
        },
    ),

    "inform": IntentDefinition(
        description="Tell the partner about something or introduce a topic.",
        specifics={
            "answer": "Answer the partner's question.",
            "share": "Share information or introduce a topic.",
            "update": "Give the latest information about something already discussed.",
        },
    ),

}



@dataclass(frozen=True, slots=True)
class Intent:
    primary: str
    specific: str | None = None

    def __post_init__(self) -> None:
        if self.primary is not None and self.primary not in INTENT_DEFINITIONS:
            raise ValueError(
                f"Unknown primary intent: {self.primary}"
            )

        if self.specific is not None and self.primary is not None:
            if self.specific not in INTENT_DEFINITIONS[self.primary].specifics:
                raise ValueError(
                    f"Specific intent '{self.specific}' not in '{self.primary}'"
                )

    @property
    def primary_description(self) -> str:
        if self.primary is None:
            return None
            
        return INTENT_DEFINITIONS[self.primary].description

    @property
    def specific_description(self) -> str | None:
        if self.specific is None:
            return None

        return INTENT_DEFINITIONS[self.primary].specifics[self.specific]

    @staticmethod
    def available_primaries() -> dict[str, str]:
        primaries = {}

        for primary in INTENT_DEFINITIONS.keys():
            primaries[primary] = INTENT_DEFINITIONS[primary].description
        
        return primaries

    @staticmethod
    def available_specifics(primary) -> dict[str, str]:
        return INTENT_DEFINITIONS[primary].specifics

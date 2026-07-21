"""
Decision Classifier Component for Eagle Advantage Lead Scoring

Classifies leads by decision readiness and intent signals.
Follows the Data Validator pattern: single class, clear interface, configurable rules.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Literal
from enum import Enum


class DecisionReadiness(str, Enum):
    """Lead decision readiness classification."""
    READY = "ready"
    CONSIDERING = "considering"
    NOT_READY = "not_ready"
    UNKNOWN = "unknown"


class IntentSignal(str, Enum):
    """Lead intent classification."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


@dataclass
class ClassificationResult:
    """Structured result of lead classification."""
    lead_id: str
    decision_readiness: DecisionReadiness
    intent_signal: IntentSignal
    confidence: float  # 0.0 to 1.0
    signals_matched: List[str]
    reasoning: str
    
    def __post_init__(self):
        if not (0.0 <= self.confidence <= 1.0):
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {self.confidence}")
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization."""
        return {
            "lead_id": self.lead_id,
            "decision_readiness": self.decision_readiness.value,
            "intent_signal": self.intent_signal.value,
            "confidence": self.confidence,
            "signals_matched": self.signals_matched,
            "reasoning": self.reasoning
        }


class DecisionClassifier:
    """
    Classifies leads by decision readiness and intent signals.
    
    Configurable rules/parameters:
    - readiness_score_threshold: minimum score for "ready" classification
    - intent_high_threshold: minimum score for "high" intent
    - intent_medium_threshold: minimum score for "medium" intent
    """
    
    def __init__(
        self,
        readiness_score_threshold: float = 0.7,
        intent_high_threshold: float = 0.8,
        intent_medium_threshold: float = 0.5,
    ):
        """
        Initialize classifier with configurable thresholds.
        
        Args:
            readiness_score_threshold: Score (0-1) required for "ready" classification
            intent_high_threshold: Score (0-1) required for "high" intent
            intent_medium_threshold: Score (0-1) required for "medium" intent
        """
        self.readiness_score_threshold = readiness_score_threshold
        self.intent_high_threshold = intent_high_threshold
        self.intent_medium_threshold = intent_medium_threshold
    
    def classify(self, lead_data: Dict) -> ClassificationResult:
        """
        Classify a lead by decision readiness and intent signals.
        
        Args:
            lead_data: Dictionary containing lead information with these optional keys:
                - lead_id (str): Unique lead identifier (required)
                - urgency (float 0-1): How urgent is their need
                - budget_mentioned (bool): Whether budget was discussed
                - timeline (str): "immediate", "soon", "later", "unknown"
                - multiple_quotes_requested (bool): Requested multiple estimates
                - contacted_competitors (bool): Evidence of shopping around
                - damage_severity (str): "severe", "moderate", "minor", "unknown"
                - weather_event (bool): Recent storm/weather damage
                - previous_contacts (int): Number of times contacted
                - responded_to_followup (bool): Responsive to outreach
                - website_visits (int): Number of website visits
                - form_submissions (int): Number of form submissions
        
        Returns:
            ClassificationResult with decision readiness and intent classification
        """
        lead_id = lead_data.get("lead_id", "unknown")
        
        # Calculate readiness score (0-1)
        readiness_score = self._calculate_readiness_score(lead_data)
        
        # Calculate intent score (0-1)
        intent_score = self._calculate_intent_score(lead_data)
        
        # Classify readiness
        decision_readiness = self._classify_readiness(readiness_score)
        
        # Classify intent
        intent_signal = self._classify_intent(intent_score)
        
        # Collect matched signals for reasoning
        signals_matched = self._get_matched_signals(lead_data)
        
        # Confidence is based on data completeness and signal strength
        confidence = self._calculate_confidence(lead_data, readiness_score, intent_score)
        
        # Build reasoning string
        reasoning = self._build_reasoning(
            decision_readiness, intent_signal, signals_matched, readiness_score, intent_score
        )
        
        return ClassificationResult(
            lead_id=lead_id,
            decision_readiness=decision_readiness,
            intent_signal=intent_signal,
            confidence=confidence,
            signals_matched=signals_matched,
            reasoning=reasoning
        )
    
    def _calculate_readiness_score(self, lead_data: Dict) -> float:
        """Calculate decision readiness score (0-1)."""
        score = 0.0
        weight_sum = 0.0
        
        # Timeline signal (weight: 0.3)
        timeline = lead_data.get("timeline", "unknown").lower()
        if timeline == "immediate":
            score += 1.0 * 0.3
        elif timeline == "soon":
            score += 0.7 * 0.3
        elif timeline == "later":
            score += 0.3 * 0.3
        weight_sum += 0.3
        
        # Budget mentioned (weight: 0.25)
        if lead_data.get("budget_mentioned"):
            score += 1.0 * 0.25
        weight_sum += 0.25
        
        # Multiple quotes requested (weight: 0.2)
        if lead_data.get("multiple_quotes_requested"):
            score += 0.9 * 0.2
        weight_sum += 0.2
        
        # Damage severity (weight: 0.15)
        severity = lead_data.get("damage_severity", "unknown").lower()
        if severity == "severe":
            score += 1.0 * 0.15
        elif severity == "moderate":
            score += 0.6 * 0.15
        elif severity == "minor":
            score += 0.3 * 0.15
        weight_sum += 0.15
        
        # Responsive to followup (weight: 0.1)
        if lead_data.get("responded_to_followup"):
            score += 1.0 * 0.1
        weight_sum += 0.1
        
        return min(score / weight_sum, 1.0) if weight_sum > 0 else 0.0
    
    def _calculate_intent_score(self, lead_data: Dict) -> float:
        """Calculate purchase intent score (0-1)."""
        score = 0.0
        weight_sum = 0.0
        
        # Urgency (weight: 0.2)
        urgency = lead_data.get("urgency", 0.0)
        if isinstance(urgency, (int, float)):
            score += min(urgency, 1.0) * 0.2
        weight_sum += 0.2
        
        # Contacted competitors (weight: 0.25)
        if lead_data.get("contacted_competitors"):
            score += 0.95 * 0.25
        weight_sum += 0.25
        
        # Weather event (weight: 0.15)
        if lead_data.get("weather_event"):
            score += 0.85 * 0.15
        weight_sum += 0.15
        
        # Previous contacts (weight: 0.15)
        contacts = lead_data.get("previous_contacts", 0)
        if contacts >= 3:
            score += 0.8 * 0.15
        elif contacts >= 2:
            score += 0.6 * 0.15
        elif contacts >= 1:
            score += 0.4 * 0.15
        weight_sum += 0.15
        
        # Website visits (weight: 0.15)
        visits = lead_data.get("website_visits", 0)
        if visits >= 5:
            score += 0.9 * 0.15
        elif visits >= 2:
            score += 0.6 * 0.15
        elif visits >= 1:
            score += 0.3 * 0.15
        weight_sum += 0.15
        
        # Form submissions (weight: 0.1)
        submissions = lead_data.get("form_submissions", 0)
        if submissions >= 2:
            score += 1.0 * 0.1
        elif submissions >= 1:
            score += 0.7 * 0.1
        weight_sum += 0.1
        
        return min(score / weight_sum, 1.0) if weight_sum > 0 else 0.0
    
    def _classify_readiness(self, score: float) -> DecisionReadiness:
        """Classify readiness based on score."""
        if score >= self.readiness_score_threshold:
            return DecisionReadiness.READY
        elif score >= self.readiness_score_threshold * 0.6:
            return DecisionReadiness.CONSIDERING
        else:
            return DecisionReadiness.NOT_READY
    
    def _classify_intent(self, score: float) -> IntentSignal:
        """Classify intent based on score."""
        if score >= self.intent_high_threshold:
            return IntentSignal.HIGH
        elif score >= self.intent_medium_threshold:
            return IntentSignal.MEDIUM
        elif score > 0.1:
            return IntentSignal.LOW
        else:
            return IntentSignal.NONE
    
    def _get_matched_signals(self, lead_data: Dict) -> List[str]:
        """Extract human-readable matched signals."""
        signals = []
        
        if lead_data.get("budget_mentioned"):
            signals.append("budget_discussed")
        if lead_data.get("multiple_quotes_requested"):
            signals.append("shopping_actively")
        if lead_data.get("contacted_competitors"):
            signals.append("contacted_competitors")
        if lead_data.get("weather_event"):
            signals.append("recent_damage")
        if lead_data.get("damage_severity") in ("severe", "moderate"):
            signals.append("significant_damage")
        if lead_data.get("timeline") in ("immediate", "soon"):
            signals.append("urgent_timeline")
        if lead_data.get("responded_to_followup"):
            signals.append("responsive_to_outreach")
        
        return signals
    
    def _calculate_confidence(self, lead_data: Dict, readiness: float, intent: float) -> float:
        """Calculate confidence based on data completeness and signal strength."""
        # Data completeness (how many fields were provided)
        expected_fields = [
            "lead_id", "urgency", "budget_mentioned", "timeline",
            "multiple_quotes_requested", "contacted_competitors",
            "damage_severity", "weather_event", "previous_contacts",
            "responded_to_followup", "website_visits", "form_submissions"
        ]
        provided_count = sum(1 for field in expected_fields if field in lead_data)
        completeness = provided_count / len(expected_fields)
        
        # Signal strength (average of readiness and intent scores)
        signal_strength = (readiness + intent) / 2.0
        
        # Combined confidence
        confidence = (completeness * 0.4) + (signal_strength * 0.6)
        return min(confidence, 1.0)
    
    def _build_reasoning(
        self,
        readiness: DecisionReadiness,
        intent: IntentSignal,
        signals: List[str],
        readiness_score: float,
        intent_score: float
    ) -> str:
        """Build human-readable reasoning string."""
        parts = []
        
        # Readiness reasoning
        if readiness == DecisionReadiness.READY:
            parts.append(f"Lead is decision-ready (readiness: {readiness_score:.1%})")
        elif readiness == DecisionReadiness.CONSIDERING:
            parts.append(f"Lead is actively considering (readiness: {readiness_score:.1%})")
        else:
            parts.append(f"Lead is not yet decision-ready (readiness: {readiness_score:.1%})")
        
        # Intent reasoning
        if intent == IntentSignal.HIGH:
            parts.append(f"Strong purchase intent (intent: {intent_score:.1%})")
        elif intent == IntentSignal.MEDIUM:
            parts.append(f"Moderate purchase intent (intent: {intent_score:.1%})")
        elif intent == IntentSignal.LOW:
            parts.append(f"Low purchase intent (intent: {intent_score:.1%})")
        else:
            parts.append(f"No clear intent signal (intent: {intent_score:.1%})")
        
        # Signals reasoning
        if signals:
            parts.append(f"Matched signals: {', '.join(signals)}")
        
        return " | ".join(parts)
